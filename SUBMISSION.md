# ContextCon submission checklist — FixOnce

Official page: https://www.hackerearth.com/lp/challenges/contextcon
Deadline: **Sunday 17 Jan 2027, 11:59 PM PT = Monday 18 Jan 2027, 14:59 WIB**
Prizes: $10,000 — Grand $4,000 · Runner-up $2,500 · 2nd $1,500 ·
Best use of shared memory $1,000 · People's choice $1,000

## Rules verified (9 Dec 2026, official page)

- Free to enter; Meko free tier (no card). Solo OK (teams 1–4).
- Every project must use Meko as its context layer (any model, any MCP client).
- Submit: (1) recorded demo video, **under 5 minutes**; (2) public GitHub repo
  with setup instructions; (3) optional docs (architecture, Meko usage, metrics).
- Judging: Use of Meko 30% · Impact 25% · Technical 20% · Innovation 15% ·
  Presentation 10%.
- Theme: **02 Agentic support — "Never Solve It Twice"**.
- Registration needs: name, email, company, LinkedIn profile, GitHub profile.
- Judging 18–24 Jan 2027 (Yugabyte experts); Final Demo Day TBD (online);
  winners announced Feb 2027.
- No rule requires the builder's own voice or face in the video — AI voiceover
  is used (the rules only ask for a recorded video walkthrough under 5 minutes).

## What is ready (in this repo)

- [x] Working app: 3 agents on one live Meko datapack (MCP, real server)
- [x] Demo scenario end-to-end, measured (97.7% context tokens saved)
- [x] Demo video (mp4, <5 min): `video/fixonce-demo.mp4`
- [x] README with setup, architecture, Meko usage map, measured results
- [ ] Public GitHub repo — create + push (see below)
- [ ] HackerEarth registration + submission form (needs browser + user)

## Steps needing the main agent / user (browser)

### 1. Create the GitHub repo (can be done by the main agent via `gh`)
```bash
cd ~/workspace/hackathon-contextcon
gh repo create fixonce --public --description "FixOnce — Never Solve It Twice: multi-agent support desk on one shared Meko datapack (ContextCon 2026)" 
git init -b main && git add -A && git commit -m "FixOnce: multi-agent support desk on shared Meko memory (ContextCon)"
git remote add origin https://github.com/edwinibnu97/fixonce.git
git push -u origin main
```
Then put the repo URL in README.md (replace the placeholder) and in the
submission form.

### 2. Upload the demo video to YouTube (user, from phone)
- File: `video/fixonce-demo.mp4` (in this folder; also copy to the phone)
- YouTube Studio → Create → Upload → title:
  **"FixOnce — Never Solve It Twice | ContextCon 2026 (Meko shared memory)"**
- Description: copy the first 3 paragraphs of README.md + repo URL.
- Visibility: **Unlisted** is enough for the judges (or Public).
- Copy the video URL into the submission form + README.md.

### 3. Register + submit on HackerEarth (user / main agent, browser)
- Open https://www.hackerearth.com/lp/challenges/contextcon → "Register to build"
- Register with **edwinibnu74@gmail.com** (NEVER edwinibnu97@gmail.com — protected).
  Fields: name, email, company (use "Independent" / self-employed), LinkedIn
  profile, GitHub profile (edwinibnu97).
- Team: solo (1 person).
- Submit before **18 Jan 2027 14:59 WIB**: paste the YouTube link + GitHub repo
  URL, add the README description. Keep a screenshot of the confirmation.

## After submitting
- Judging 18–24 Jan 2027. Finalists demo live on Demo Day (date TBD) — keep the
  app runnable (`./run.sh`) so a live demo is possible.
- If selected for People's Choice, the community votes — link will be shared then.
