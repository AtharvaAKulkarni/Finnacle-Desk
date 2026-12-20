# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

### Module 1
**Question 4 (retries):** The system uses exponential backoff with 3 retries when the Gemini API fails. Each wait doubles (1s, 2s, 4s) to give the service time to recover, then returns an apology if all retries fail.

**Question 5 (data safety):** All employee data is made-up test data in `data/employees.csv` and `data/expense_claims.csv`. API keys stay in `.env` and are never committed. The asker's identity comes from the route's context, never from user input.

**Question 7 (cost/latency):** Module 1 uses 1 AI call per question. Test answers show ~500-2000 input tokens and ~20-100 output tokens per call, costing fractions of a cent at paid rates.

### Module 2
**Question 2 (correctness):** The answer quotes rule IDs like FIN-001 from the handbook search results. Code in `handler.py` removes any rule ID the model invents that wasn't in the retrieved passages, preventing hallucinations.

**Question 6 (algorithms):** The handbook search uses vector embeddings with cosine similarity to find the top-k (k=3) most relevant passages, finding meaning rather than exact word matches. A set of returned rule IDs enables O(1) membership checking to catch invented rules.

**Question 7 (cost):** Module 2 adds 1 embedding call per question (6-12 tokens) plus the AI call. Total cost per answer remains under $0.001 at paid rates.

### Module 3a
**Question 3 (guardrails):** The claims tool in `tools.py` has no employee_id parameter—it only queries the caller's own claims. A refusal in `handler.py` blocks requests for other employees' data before any AI call happens, seen in the eval case `someone-elses-claims` (0 Gemini calls).

**Question 5 (data to model):** The agent gets only the asker's own claims from `claims_store.py`. The employee ID comes from the route's authentication context, never from the message text, preventing injection attacks.

**Question 7 (cost):** Claim queries add 1 AI call. The eval shows cases like `own-claim` use 2 total calls (1 for understanding + 1 for answering with claim data).

### Module 3b
**Question 1 (architecture):** The agent is a LangGraph workflow in `agent.py` with fixed steps: model → tool → model, with a 4-call limit enforced at edges. This prevents infinite loops while allowing multi-step reasoning.

**Question 3 (guardrails):** The employee ID guard uses regex pattern matching before any AI call. The agent's call limit (4 calls max) prevents runaway costs. Both are in `agent.py`.

**Question 6 (algorithms):** The agent is a directed graph with deterministic edges that check call limits. The guard uses pattern matching (regex) for O(1) detection of employee IDs in requests.

**Question 7 (cost):** Agent cases use 2-3 AI calls: one for routing, one or two for execution. The eval case `own-claim` shows 2 calls total with ~1200 input tokens and ~50 output tokens.

### Module 4
**Question 3 (guardrails):** Approval decisions happen in `claim_decision.py`, not by the AI. The code checks each rule against the rule card and claim data, then AUTO-001 approves only if all rules pass.

**Question 6 (algorithms):** The rule card in `data/rule_card.csv` is a decision table: each row maps (rule, parameter, grade) → value. Duplicate detection uses a set of (vendor, date) tuples for O(1) lookup per claim.

**Question 7 (cost):** Receipt processing adds 1 AI call with image input (~1300-1400 input tokens per receipt). The eval case `receipt-duplicate` shows 1 call with 1358 input and 174 output tokens.

### Module 5
**Question 3 (guardrails):** Manager approval links in `approvals.py` use HMAC signatures (SHA-256 hash) to prevent tampering. The database update is conditional (`WHERE status = 'manager_review'`) ensuring exactly-once execution even if clicked twice.

**Question 6 (algorithms):** Claims follow a state machine: waiting → approved/refused/manager_review → decided. The exactly-once pattern uses a cryptographic signature on the link and a conditional SQL update to ensure the first click wins.

### Module 6
**Question 1 (architecture):** The eval suite in `evals/scenarios.yaml` has 14 cases covering questions, receipts, edge cases, and security (prompt injection). They run in replay mode on GitHub CI using pre-recorded responses, requiring no API keys.

**Question 2 (correctness):** The evals test citation accuracy (`cites FIN-001`), hallucination detection (`says_no_such_rule`), and security (the `receipt-hidden-instruction` case tests prompt injection resistance). The report shows 0% hallucination rate across 5 answer cases.

**Question 7 (cost/latency):** The eval report shows 16 AI calls across 14 cases, 16,752 input and 1,598 output tokens total, costing ~$0.009 at paid rates. Median latency is 3.73s per case (recorded live, not in replay).
