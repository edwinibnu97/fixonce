"""Async wrapper around the local Meko MCP server (http://127.0.0.1:7777/mcp).

One persistent MCP session; all calls serialised with a lock because a
single ClientSession is not safe for concurrent use.
"""
import asyncio
import base64
import hashlib
import json
from typing import Any

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

MEKO_MCP_URL = "http://127.0.0.1:7777/mcp"


class MekoClient:
    def __init__(self, url: str = MEKO_MCP_URL):
        self.url = url
        self._lock = asyncio.Lock()
        self._cm = None
        self._session: ClientSession | None = None

    async def connect(self):
        self._cm = streamable_http_client(self.url)
        read, write = await self._cm.__aenter__()
        self._session = ClientSession(read, write)
        await self._session.__aenter__()
        await self._session.initialize()

    async def close(self):
        try:
            if self._session:
                await self._session.__aexit__(None, None, None)
            if self._cm:
                await self._cm.__aexit__(None, None, None)
        except Exception:
            pass

    async def call(self, name: str, args: dict) -> Any:
        async with self._lock:
            res = await self._session.call_tool(name, args)
            texts = [c.text for c in res.content if hasattr(c, "text")]
            if not texts:
                return None
            try:
                return json.loads(texts[0])
            except json.JSONDecodeError:
                return texts[0]

    # ---- convenience wrappers -------------------------------------------------
    async def conversation_create(self, datapack_id=None, session_id="", title=None):
        args = {"session_id": session_id}
        if datapack_id:
            args["datapack_id"] = datapack_id
        if title:
            args["title"] = title
        return await self.call("conversation_create", args)

    async def conversation_add_message(self, conversation_id, input_text, output_text,
                                       reasoning=None, plan=None, metadata=None,
                                       datapack_id=None, agent_id=None):
        args = {"conversation_id": conversation_id, "input": input_text, "output": output_text}
        if reasoning:
            args["reasoning"] = reasoning
        if plan:
            args["plan"] = plan
        if metadata:
            args["metadata"] = json.dumps(metadata) if isinstance(metadata, dict) else metadata
        if datapack_id:
            args["datapack_id"] = datapack_id
        if agent_id:
            args["agent_id"] = agent_id
        return await self.call("conversation_add_message", args)

    async def context_search(self, conversation_id, query, datapack_id=None, agent_id=None, limit=5):
        args = {"conversation_id": conversation_id, "query": query, "limit": limit}
        if datapack_id:
            args["datapack_id"] = datapack_id
        if agent_id:
            args["agent_id"] = agent_id
        return await self.call("context_search", args)

    async def memory_add(self, conversation_id, text, datapack_id=None, agent_id=None, metadata=None):
        args = {"conversation_id": conversation_id, "text": text}
        if datapack_id:
            args["datapack_id"] = datapack_id
        if agent_id:
            args["agent_id"] = agent_id
        if metadata:
            args["metadata"] = json.dumps(metadata) if isinstance(metadata, dict) else metadata
        return await self.call("memory_add", args)

    async def memory_search(self, conversation_id, query, datapack_id=None, agent_id=None):
        args = {"conversation_id": conversation_id, "query": query}
        if datapack_id:
            args["datapack_id"] = datapack_id
        if agent_id:
            args["agent_id"] = agent_id
        return await self.call("memory_search", args)

    async def memory_get_all(self, conversation_id, datapack_id=None, promoted=False):
        args = {"conversation_id": conversation_id}
        if datapack_id:
            args["datapack_id"] = datapack_id
        # memory_get_all signature: check tool def; promoted flag may be a param
        return await self.call("memory_get_all", args)

    async def memory_promote(self, conversation_id, memory_ids, datapack_id=None, agent_id=None):
        args = {"conversation_id": conversation_id, "memory_ids": memory_ids}
        if datapack_id:
            args["datapack_id"] = datapack_id
        if agent_id:
            args["agent_id"] = agent_id
        return await self.call("memory_promote", args)

    async def knowledgebase_search(self, conversation_id, query, datapack_id, limit=5, agent_id=None):
        args = {"conversation_id": conversation_id, "query": query, "datapack_id": datapack_id, "limit": limit}
        if agent_id:
            args["agent_id"] = agent_id
        return await self.call("knowledgebase_search", args)

    async def knowledgebase_upload(self, conversation_id, filename, data: bytes,
                                   datapack_id=None, agent_id=None, content_type="text/markdown"):
        """Upload a file to the knowledge base. Returns the document status dict."""
        sha = hashlib.sha256(data).hexdigest()
        head = base64.b64encode(data[:3072]).decode()
        args = {"conversation_id": conversation_id, "filename": filename,
                "content_hash": sha, "content_head_base64": head, "size": len(data)}
        if datapack_id:
            args["datapack_id"] = datapack_id
        if agent_id:
            args["agent_id"] = agent_id
        res = await self.call("knowledgebase_upload_document", args)
        # res: {upload_url, document_key, already_uploaded, ...} (shape varies)
        if isinstance(res, dict) and res.get("already_uploaded"):
            return res
        url = None
        key = None
        fields = {}
        if isinstance(res, dict):
            url = res.get("url") or res.get("upload_url")
            key = res.get("key") or res.get("document_key")
            fields = res.get("fields") or {}
        if url:
            files = {"file": (filename, data, content_type)}
            # Meko wants form fields first, then the file. trust_env=False: the
            # sandbox proxy env vars must not apply to localhost.
            async with httpx.AsyncClient(timeout=120, trust_env=False) as http:
                r = await http.post(url, data=fields, files=files)
                r.raise_for_status()
        if key:
            return await self.call("knowledgebase_document_status",
                                   {"conversation_id": conversation_id, "document_key": key,
                                    **({"datapack_id": datapack_id} if datapack_id else {})})
        return res

    async def artifact_put(self, conversation_id, filename, data: bytes, content_type,
                           datapack_id=None, agent_id=None):
        args = {"conversation_id": conversation_id, "filename": filename,
                "content_base64": base64.b64encode(data).decode(),
                "content_type": content_type}
        if datapack_id:
            args["datapack_id"] = datapack_id
        if agent_id:
            args["agent_id"] = agent_id
        return await self.call("artifact_put", args)

    async def artifact_get(self, conversation_id, content_hash, datapack_id=None):
        args = {"conversation_id": conversation_id, "content_hash": content_hash}
        if datapack_id:
            args["datapack_id"] = datapack_id
        return await self.call("artifact_get", args)

    async def datapack_list(self, conversation_id):
        return await self.call("datapack_list", {"conversation_id": conversation_id})

    async def datapack_create(self, conversation_id, name):
        return await self.call("datapack_create", {"conversation_id": conversation_id, "name": name})

    async def datapack_describe(self, conversation_id, datapack_id):
        return await self.call("datapack_describe",
                               {"conversation_id": conversation_id, "datapack_id": datapack_id})

    async def datapack_metrics(self, conversation_id, datapack_id=None):
        args = {"conversation_id": conversation_id}
        if datapack_id:
            args["datapack_id"] = datapack_id
        return await self.call("datapack_metrics", args)

    async def conversation_list(self, conversation_id, datapack_id=None, limit=20):
        args = {"conversation_id": conversation_id, "limit": limit}
        if datapack_id:
            args["datapack_id"] = datapack_id
        return await self.call("conversation_list", args)
