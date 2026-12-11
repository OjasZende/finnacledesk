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

1. module 01 : the agent takes the input, agent calls the gemini api, gemini api processes the input prompt and gives out the output.
  module 02: A RAG is introduced, we provide a set of rules, the agent answers only according to the context of those rules. the rules are chunked, when a prompt is provided, the agent scans the rules, and then cites the rules which are given in the document.  
module 3a: model asks for the tool, but the code doesnt return the tool yet. it will happen after module 3b.  
module 3b: The gemini checks whether the asker id is valid, next it asks mcp server for either tools or handbook, then accordingly it runs the tool or scans the handbook and then returns the output.  
module 4: gemini scans the receipt and then prints the values. then a python code checks duplication, duration, grade. anything malicious is sent to the manager.  
module 6: there are three parts here, live, record and replay. Evals CI scan the model behaviour after every push and checks whether there is any difference between before and after the push. 

2. I know the AI's answer is right by verifying if the citation provided by it is present in the rules.
module 3a: the model is not allowed to return someone else's expense claim, it does that by checking the asker id and ctx.  
module 6: the ai's answer can be checked by checking the evals whether they are right or wrong.

3.  module 3a: the agent is not allowed to read the direct claims, it is handled by ctx.  
module 3b: the agent is not allowed to check the direct claims of the asker as well as not take more than 4 calls, it is enforced by keeping a track of the count in the state.  
module 4: agent is not allowed to act as brain and take any decision, it happens only through code.  
module 5: the agent is not allowed to approve indefinite claims or the claims which are not obeying the rules. it is also not allowed to override the approve or reject once its clicked. it is enforced using the python code where we return true for the approval only if the cursor.rowcount is 1.

4. module 01: The model tries again and again for 3 times, with each retry taking a exponentially higher time. and at the end if nothing happens or fails to connect then generate an error response  

5. All the data goes to the agent except the .env files. they go to gitignore and stay on your computer.  
module 3a: model only calls the tool, only the tool docstring goes to the model, asker never taken from the message.  

6. Module 02: algorithm is similarity search performed on vectors. Due to we have to find the most similar or the most related answer to the prompt. the rag rules are chunked and stored as vectors, similarly input is processed/ embedded/ tokenised in the form of vectors and then similarity search is performed in vector databases. then cosine thetha is derived and then we subtract it from 1 and then the smallest answer is considered.  
module 3b: agent uses a graph (langraph) to keep track of the states and loop around max up to 4 times. , the guard uses string check on the employee id input before giving it to the model, if employee id and asker id is not matched then id is not sent to the model.  
module 4: rule card uses decision table from the file. duplicate check uses set/dictionary to check earlier claims of employees.  
module 5: the claims life uses a state machine which tracks the states of claims so that once you ahead in the approval stage as a manger, you cannot go back. also it uses one change update (idempotent) rule so that changes can be made only once. to secure the links of approve and reject, it uses hmac-sha256 so that even one character change in the link refuses the link.

7. module 01: each answer costs input tokens + output tokens
  module 02: input tokens + similarity search + output tokens  
module 3a: input tokens + tool fetch + output tokens.  
module 3b: input tokens + tools fetch + tool run + output tokens  
module 4: input tokens + image process + rules check + output tokens  
module 6: input tokens + recording processing + output tokens.

8. module 01: I built a small gemini wrapper, which was getting the input and then calling the api and processing the output. I worked on kiro, pasting the prompts provided and checking at each stop. tags were module 01. kiro recommended retries to be calculated at different speeds. i rejected it and gave what was recommended to calculate the retries exponentially.  
module 02: I built a rag agent which after processing input, scans the rules and gives the output only according to the rule document provided by citing the rules. tags are module-2. every recommendation of kiro was according to the plan.  
module 3a: i built a check expense claims tool which gets the asker id and outputs the expense claims of the asker id. module 3 tag. currently only the tool is built, 3b will build the caller.  
module 3b: i built a agent that first checks the employee id with asker id before passing anything to model, then it calls the model to fetch mcp tools or handbook rules, then model runs the tools or checks rules using similarity search and then gives the output accordingly.  
module 4: i built the agent which checks the uploaded receipt, scans the receipt, and then performs checks of duplication, duration, and grade to verify uploaded employee claims.  
module 5: i built a manager approval stage so that the claims which are not auto approved or not auto rejected, they are sent to the manager which then approves/rejects and confirms the approval. tag is module 5.  
module 6: built an evals ci which checks the model behaviour before and after the push using github actions. 
