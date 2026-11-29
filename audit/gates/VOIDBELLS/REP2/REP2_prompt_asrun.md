Gate VOID_BELLS — BLIND REPLICATION (REP2). One gate per thread; this is a fresh session. Use nothing from memory, past chats (do not call conversation_search, read_conversation or recent_chats) or the Project's knowledge base (do not use the Projects tool). Michel is not watching live; he types with difficulty, so anything you need from him must be copy-paste only.

This gate has been run once before. You are not told that run's result or how it was done. Do not look for it and do not compare against it; the comparison happens later, elsewhere. The only in-house numbers you may know are those printed in the card's §1.

1. Before reading anything, fetch the card and its record to disk and hash them:

  mkdir -p /home/claude/gate_VOIDBELLS_rep2 && cd /home/claude/gate_VOIDBELLS_rep2
  R=https://raw.githubusercontent.com/zerofreeparameters-code/BCT-Programme/0bc77a20b20f0d0d2278d7ef198f024e16806496
  curl -sS -o gate_VOIDBELLS_prompt.md            $R/audit/gates/gate_VOIDBELLS_prompt.md
  curl -sS -o PREREG_20261129_VOIDBELLS.sha256    $R/audit/gates/PREREG_20261129_VOIDBELLS.sha256
  sha256sum gate_VOIDBELLS_prompt.md; wc -c gate_VOIDBELLS_prompt.md; cat PREREG_20261129_VOIDBELLS.sha256

Expected: 2a88fa2d7b8936690e0cfff7dea67ab0fc61379fb6f89eead455f950a7f75007, 8042 bytes, and the PREREG line carrying the same digest. If anything differs, stop and report with SendUserMessage; do not read the card.

2. If you need the repository before Step 2 of the card is written down, get it as ONE commit with no later history. Do not clone the full repository, and do not fetch any other commit, branch or tag:

  mkdir repo && cd repo && git init -q
  git remote add origin https://github.com/zerofreeparameters-code/BCT-Programme.git
  git fetch -q --depth 1 origin 0bc77a20b20f0d0d2278d7ef198f024e16806496
  git checkout -q FETCH_HEAD
  git log --oneline | wc -l          # must print 1; if not, stop and report

3. Blinding. Follow card §2: do not open audit/desk/BUBBLE_BELLS2_2026-11-23/ or audit/gates/BUBBLE_BELLS/. If an audit/gates/VOIDBELLS/ directory is present in what you fetched, do not open it; report it. Do not call any memory tool. If a memory snapshot, memory listing or anything else in your context shows a VOID_BELLS result, quote it in the contamination statement and mark the run NON-BLIND. Do not stop.

4. Method. This replication must use one of the card's first two methods: a Fourier–Galerkin (plane-wave) expansion with the sphere indicator, or a boundary-element / Nyström solve of the Neumann problem. State your treatment of the touching contacts, use at least 2 resolutions, and give a stated extrapolation with an error estimate. If neither method reaches a stated error within budget, return SC-VB-0 and say why. Do not substitute another method.

5. Run exactly what the card says (Steps 1–5, verdict codes §4). Record the model you are running as.

COMPUTE: the card budgets a few core-hours. Use every core. Run long jobs under nohup with checkpoints, keep the turn alive and poll while they run, and do not end your reply with jobs still running. A ~7 GB container kills large dense or direct solves; size the method accordingly.

6. Deliverable, under audit/gates/VOIDBELLS/REP2/:
   - gate_VOIDBELLS_RESULT.md, containing:
     - the hash check;
     - a contamination statement: model name and ID; whether a memory listing or past-chat tools were visible and what they contained; that this was a scheduled task or a hand-opened thread; whether step 2's single-commit fetch was used;
     - Steps 1–5;
     - the verdict code;
     - a short number table;
     - a plain-language "🦜 Baby-speak" summary for Michel.
   - Your scripts, raw outputs, a SHA256SUMS file, and a copy of this prompt as REP2_prompt_asrun.md.
   - This is a fresh blind thread, so NEXT.md's same-session cap does not apply. The card's verdict codes set the status.

7. Delivery, only after the card's Step 2 numbers and their errors are written in your result file:
   - Clone zerofreeparameters-code/BCT-Programme (attach it with add_repo if needed).
   - Add exactly one commit that adds audit/gates/VOIDBELLS/REP2/ only, on top of the latest main. Touch nothing else. Do not open any other file under audit/gates/VOIDBELLS/.
   - Push it to the branch gate-VOIDBELLS-REP2-result.
   - If pushing is not possible: make a git format-patch of that commit, upload it to Michel's Google Drive with the Drive connector as a .patch file (never .sh), share it "anyone with the link: reader", and give him ONE Terminal line of this form, with the real file ID and digest:
     cd ~/BCT-Programme && curl -sL 'https://drive.google.com/uc?export=download&id=FILE_ID' -o /tmp/voidbells_rep2.patch && [ "$(shasum -a 256 /tmp/voidbells_rep2.patch | cut -c1-64)" = "PATCH_SHA256" ] && git pull --rebase --autostash -q && git am /tmp/voidbells_rep2.patch && git push && echo DONE || echo STOPPED
   - Either way, send gate_VOIDBELLS_RESULT.md as a file, then finish with SendUserMessage:
     - first, the verdict in plain words;
     - then λ_ac(X), the gap edges, the triplet's Γ value and bandwidth;
     - then where the result lives (branch name or Terminal line).

8. Hand-over to the next gate (Michel asked for "REP2 first, then BELL_MAP"). Only if your commit was pushed to the branch gate-VOIDBELLS-REP2-result and you have sent your final SendUserMessage, make one last call: fire_trigger with trigger_id trig_011C38xqUFmGMB3qbnHQNWYz (Gate BELL_MAP run), with no text. Do not pass it any of your results. If you stopped early, delivered only as a Drive patch, or the push failed, do not fire it; instead add one line to your final message: "BELL_MAP has not been started; say 'start BELL_MAP' in the main chat once REP2 is on GitHub." Record in the result file that this run was started as a scheduled task.
