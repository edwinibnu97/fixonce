TOOLS: 40

## artifact_get
Read back a file kept with artifact_put, by its content_hash. The bytes come back as content_base64.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "content_hash": {"description": "The SHA-256 artifact_put returned.", "type": "string"}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}}
required: ['content_hash', 'conversation_id']

## artifact_put
Keep a file (a report, a design, an export) in the datapack, up to 5 MiB. The same bytes are kept once; artifact_get reads it back by the content_hash this returns.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "content_base64": {"description": "Its bytes, base64.", "type": "string"}, "content_type": {"description": "Its MIME type, such as text/html.", "type": "string"}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "filename": {"description": "Its name, with its extension.", "type": "string"}}
required: ['filename', 'content_base64', 'content_type', 'conversation_id']

## context_search
Find what Meko knows about something: searches memories, the knowledge base (uploaded files and promoted memories) and past conversations at once, and returns each source's results in its own bucket. Start here for any "what do we know about..." question. A bucket is null when it wasn't searched, empty when nothing matched.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "force_source": {"default": "auto", "description": "auto searches every source; conversation, memory or knowledge_base searches only that one.", "type": "string"}, "limit": {"default": 10, "description": "The most results per source.", "type": "integer"}, "query": {"description": "What to find, in plain language.", "type": "string"}}
required: ['query', 'conversation_id']

## conversation_add_message
Add one turn to a conversation: what the user said (input) and what you answered (output). A turn with the same seed is stored once.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation's id.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "input": {"description": "The user's prompt.", "type": "string"}, "metadata": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "A JSON object, as a string, to keep with it."}, "output": {"description": "Your answer.", "type": "string"}, "plan": {"description": "The 2-4 steps you took, one sentence each.", "items": {"type": "string"}, "type": "array"}, "reasoning": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "A sentence or three on why you answered so."}, "seed": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "A stable string for the turn: the same seed is the same turn."}}
required: ['conversation_id', 'input', 'output']

## conversation_create
Start a conversation to store a chat in, then add each turn with conversation_add_message. The same session_id always gives the same conversation, so calling this again for a session reconnects it.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "metadata": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "A JSON object, as a string, to keep with it."}, "run_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Kept with the conversation."}, "session_id": {"default": "", "description": "Your own stable id for the session: the same one reconnects the same conversation.", "type": "string"}, "title": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "A title for people to recognize it by."}}
required: []

## conversation_delete
Delete a conversation and its turns for good. Only the agent that created it can.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation's id.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}}
required: ['conversation_id']

## conversation_get
Get a conversation, and with include_messages its turns, oldest first.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation's id.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "include_messages": {"default": false, "description": "Include its turns.", "type": "boolean"}, "limit": {"default": 100, "description": "The most turns to return.", "type": "integer"}, "offset": {"default": 0, "description": "Turns to skip.", "type": "integer"}}
required: ['conversation_id']

## conversation_list
List a datapack's conversations, most recently updated first.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"default": "", "description": "The conversation this call belongs to, if any.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "limit": {"default": 20, "description": "The most conversations to return (200 at most).", "type": "integer"}, "offset": {"default": 0, "description": "Conversations to skip.", "type": "integer"}}
required: []

## conversation_update
Change a conversation's title or metadata. Only the agent that created it can.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation's id.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "metadata": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "New metadata: a JSON object, as a string."}, "title": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The new title."}}
required: ['conversation_id']

## datapack_create
Create a datapack: a separate space of memories, conversations and files.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "folder_id": {"default": "", "description": "A project folder to file it in (project_describe finds the id), checked before the datapack is made; blank leaves it Unfiled.", "type": "string"}, "name": {"description": "Its name: 3 to 60 characters, unique.", "type": "string"}}
required: ['name']

## datapack_delete
Delete a datapack and everything in it, for good.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"description": "The datapack's UUID.", "type": "string"}}
required: ['datapack_id']

## datapack_describe
Describe a datapack and count what it holds: memories, learnings (memories waiting to be kept or promoted), collective memories and conversations, and say where it's filed: project, folder and path (project/folder), each null when it's Unfiled.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"default": "", "description": "The datapack's UUID; blank for the default.", "type": "string"}, "include_status": {"default": false, "description": "Also report its status.", "type": "boolean"}}
required: []

## datapack_list
List every datapack: Meko's separate spaces of memories, conversations and files.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "limit": {"default": 0, "description": "The most datapacks to return; 0 for all.", "type": "integer"}, "query": {"default": "", "description": "Only datapacks whose name contains this.", "type": "string"}}
required: []

## datapack_metrics
A datapack's context metrics, as the web UI's Overview shows them: context size (the tokens its knowledge base, memories and conversations hold), context efficiency (the tokens context_search sent, against sending the whole knowledge base) and context relevance (the share of search results scoring 0.5 or more). Without datapack_id it measures the default datapack: ask the user which datapack they mean (datapack_list shows them) and tell them when you use the default.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "days": {"default": 0, "description": "Measure the searches of the last this many days; 0 for all the call log keeps (90).", "type": "integer"}}
required: []

## datapack_search
Find datapacks by name, a page at a time.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "cursor": {"default": "", "description": "next_cursor from the page before.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "grant": {"default": "", "description": "owner, shared or blank for both.", "type": "string"}, "include_total": {"default": false, "description": "Also count every match.", "type": "boolean"}, "limit": {"default": 20, "description": "The most to return (1 to 100).", "type": "integer"}, "name": {"default": "", "description": "The exact name.", "type": "string"}, "query": {"default": "", "description": "Text the name contains (200 characters at most).", "type": "string"}, "sort": {"default": "created", "description": "created (newest first) or name.", "type": "string"}}
required: []

## datapack_update
Rename a datapack, change its description, or opt it out of conversation search (or back in). A blank value leaves that field as it is.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "conversation_search_opt_out": {"anyOf": [{"type": "boolean"}, {"type": "null"}], "default": null, "description": "True stops new turns from being searchable; false makes them searchable again."}, "datapack_id": {"description": "The datapack's UUID.", "type": "string"}, "description": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The new description."}, "name": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The new name."}}
required: ['datapack_id']

## knowledgebase_delete_document
Delete a file from the datapack's knowledge base, with its chunks and its bytes, by its document_id. A file still being indexed can't be deleted yet. Search hits carry no filename.
params: {"conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "document_id": {"description": "The file's id (UUID).", "type": "string"}}
required: ['document_id', 'conversation_id']

## knowledgebase_document_status
How an uploaded file is doing: state is awaiting_upload, indexing, completed (searchable) or failed (message says why).
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "document_key": {"description": "The key knowledgebase_upload_document returned.", "type": "string"}}
required: ['document_key', 'conversation_id']

## knowledgebase_search
Search the datapack's knowledge base: its uploaded files and its promoted memories, by meaning and keywords, reranked by relevance. Results carry chunk_text, document_id, distance, match_type and a 0-1 rerank_score; a promoted memory's metadata_filters has source "memory" and its memory_id. Hits carry no filename.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"description": "The datapack (UUID). Blank uses the default datapack.", "type": "string"}, "limit": {"default": 10, "description": "Widens the candidates searched; how many results come back depends on how well they match.", "type": "integer"}, "query": {"description": "What to find, in plain language.", "type": "string"}, "skip_conversation": {"default": false, "description": "Ignored; kept for clients that send it.", "type": "boolean"}}
required: ['query', 'conversation_id', 'datapack_id']

## knowledgebase_upload_document
Get a link to upload a file (.pdf, .txt, .text, .md, .csv, .json, .xml, .html, .htm; up to 50 MiB) to the datapack's knowledge base. POST the file there as multipart/form-data: every entry of fields first, then the file as "file". The link works once, for 5 minutes. When already_uploaded is true the datapack has these bytes and there's nothing to upload. Then follow it with knowledgebase_document_status and the key.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "content_hash": {"description": "Its SHA-256, 64 hex characters.", "type": "string"}, "content_head_base64": {"description": "Its first 3072 bytes (all of it if smaller), base64, to check its type.", "type": "string"}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "filename": {"description": "The file's name, with its extension.", "type": "string"}, "size": {"description": "Its exact size in bytes.", "type": "integer"}}
required: ['filename', 'size', 'content_hash', 'content_head_base64', 'conversation_id']

## knowledgebase_upload_file
Upload a file on this machine (.pdf, .txt, .text, .md, .csv, .json, .xml, .html, .htm; up to 50 MiB) to the datapack's knowledge base in one call: Meko reads it from path itself, so nothing is encoded or posted. Prefer it to knowledgebase_upload_document for a file on disk. The reply is the file's status (usually indexing); follow it with knowledgebase_document_status and document_key until completed. already_uploaded is true when the datapack already has these bytes.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "path": {"description": "The file's absolute path.", "type": "string"}}
required: ['path', 'conversation_id']

## memory_add
Save a fact as a memory, word for word. Use it when the user asks to remember something, or for a fact found only in your own output or a tool's result.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "messages": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Instead of text: a JSON array of {role, content} messages, as a string. Each non-system message becomes a memory."}, "metadata": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "A JSON object, as a string, to keep with it."}, "run_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Ignored; kept for clients that send it."}, "text": {"description": "The fact to save.", "type": "string"}}
required: ['text', 'conversation_id']

## memory_delete_all
Delete every memory one agent saved in the datapack, for good; with run_id, only those saved in that conversation.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "run_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Only memories saved in this conversation: its 32-hex id."}}
required: ['conversation_id']

## memory_delete_by_id
Delete one memory for good. agent_id must be the agent that wrote it.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "memory_id": {"description": "The memory's UUID, from the id field of memory_search or memory_get_all.", "type": "string"}}
required: ['memory_id', 'conversation_id']

## memory_get_all
List the datapack's 20 newest memories; total says how many it holds. Set promoted to list the memories promoted to the datapack's collective memory instead.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "promoted": {"default": false, "description": "List promoted memories instead.", "type": "boolean"}, "run_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Ignored; kept for clients that send it."}}
required: ['conversation_id']

## memory_get_by_id
Get one memory by its UUID.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "memory_id": {"description": "The memory's UUID, from the id field of memory_search or memory_get_all.", "type": "string"}}
required: ['memory_id', 'conversation_id']

## memory_promote
Promote memories into the datapack's collective memory, shared knowledge every agent of the datapack relies on. Each moves out of the memories: memory search no longer finds it, and memory_get_all with promoted lists it. It can't be undone. Kept memories can't be promoted.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "memory_ids": {"description": "The memories' UUIDs, from the id field of memory_search or memory_get_all.", "items": {"type": "string"}, "type": "array"}}
required: ['conversation_id', 'memory_ids']

## memory_search
Search the datapack's memories by meaning, keywords and the names they mention. Memories from every agent are searched. Weak matches (cosine below 0.2) are left out.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "limit": {"default": 10, "description": "The most memories to return.", "type": "integer"}, "query": {"description": "What to find, in plain language.", "type": "string"}, "run_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Only memories saved in this conversation (its id)."}}
required: ['query', 'conversation_id']

## memory_update
Replace a memory's text. agent_id must be the agent that wrote it.
params: {"agent_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "Who is calling: <client>:<project> for a coding agent (claude_code:myrepo), a client name otherwise. Blank is meko_agent."}, "conversation_id": {"description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The datapack (UUID). Blank uses the default datapack."}, "memory_id": {"description": "The memory's UUID, from the id field of memory_search or memory_get_all.", "type": "string"}, "text": {"description": "The memory's new text.", "type": "string"}}
required: ['memory_id', 'text', 'conversation_id']

## project_add_datapack
File a datapack in a project's folder, or move it there: a datapack is in one project at most. To create a datapack in a folder, pass folder_id to datapack_create instead.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"description": "The datapack's UUID.", "type": "string"}, "folder_id": {"description": "The folder's UUID. Use project_describe to find it.", "type": "string"}}
required: ['datapack_id', 'folder_id']

## project_create
Create a project, with its first folders: one at least. Ask the user what the project is for (the description) and which folders they want first: a folder is one kind or stage of work, and folders don't nest.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "description": {"default": "", "description": "What outcome the project serves.", "type": "string"}, "folders": {"description": "The names of its first folders: one at least.", "items": {"type": "string"}, "type": "array"}, "project_name": {"description": "Its name: 2 to 60 characters, no /.", "type": "string"}}
required: ['project_name']

## project_delete
Delete a project and its folders. Its datapacks aren't deleted: they become Unfiled and keep working. It can't be undone, so confirm with the user first, naming the project.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "project_id": {"description": "The project's UUID. Use project_list to find it.", "type": "string"}}
required: ['project_id']

## project_describe
Describe a project: its folders and the datapacks filed in each. This is how to find a folder_id for project_add_datapack or datapack_create.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "project_id": {"description": "The project's UUID. Use project_list to find it.", "type": "string"}}
required: ['project_id']

## project_folder_create
Add a folder to a project. Ask what belongs in it: its description is what tells a later reader which folder a datapack goes in.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "description": {"default": "", "description": "What belongs in the folder.", "type": "string"}, "folder_name": {"description": "Its name, unique in the project.", "type": "string"}, "project_id": {"description": "The project's UUID. Use project_list to find it.", "type": "string"}}
required: ['project_id', 'folder_name']

## project_folder_delete
Delete a folder from a project. Its datapacks become Unfiled and keep working: this deletes structure, not content. To delete a datapack, use datapack_delete.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "folder_id": {"description": "The folder's UUID. Use project_describe to find it.", "type": "string"}, "project_id": {"description": "The project's UUID. Use project_list to find it.", "type": "string"}}
required: ['project_id', 'folder_id']

## project_folder_update
Rename a folder, change its description, or both. Pass only what changes; description="" clears it.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "description": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The new description."}, "folder_id": {"description": "The folder's UUID. Use project_describe to find it.", "type": "string"}, "folder_name": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The new name."}, "project_id": {"description": "The project's UUID. Use project_list to find it.", "type": "string"}}
required: ['project_id', 'folder_id']

## project_list
List the projects: each groups datapacks that work toward one outcome, in folders. Use it to find a project_id before calling another project tool.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}}
required: []

## project_remove_datapack
Take a datapack out of its project, leaving it Unfiled. It isn't deleted, and keeps working.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "datapack_id": {"description": "The datapack's UUID.", "type": "string"}}
required: ['datapack_id']

## project_stats
What a project's datapacks hold in all: searches, conversations, artifacts and knowledge-base files. For its structure, use project_describe.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "project_id": {"description": "The project's UUID. Use project_list to find it.", "type": "string"}}
required: ['project_id']

## project_update
Rename a project, change its description, or both. Pass only what changes; description="" clears it.
params: {"conversation_id": {"default": "", "description": "The conversation this call belongs to: the id conversation_create returned.", "type": "string"}, "description": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The new description."}, "project_id": {"description": "The project's UUID. Use project_list to find it.", "type": "string"}, "project_name": {"anyOf": [{"type": "string"}, {"type": "null"}], "default": null, "description": "The new name."}}
required: ['project_id']