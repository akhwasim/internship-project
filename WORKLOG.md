# Worklog

## 1. Summary

| | |
|---|---|
| Name | Wasim Akhtar |
| Problem chosen | A: Deal emails.  | |
| What works | Routing, duplicates, threads and injection flag match the labels on all 61 sample emails. AI summaries contain the key facts for 38/38 scored emails. 9/9 of my own tricky tests pass. |
| What does not work yet | Spam and injection detection rely on fixed wording. Company nickname is only the first word of the name. Scanned PDFs are not read. New unseen emails may expose more mistakes. |

## 2. AI tools I used

| Tool and model | What I used it for |  |  |
|---|---|---|---|
| Claude (Sonnet 5.6), chat | Understanding the task, planning, help with code and tests, explaining errors |  |  |
| Groq API, openai/gpt-oss-20b | Summaries inside my program |  |  |

**My setup:** VS Code, Python venv, Git. Plain chat only, no agents or rules files.

## 3. Work sessions

### Session 1: 

* **Goal:** understand the task and build a working version
* **What I asked the AI to do:** explain the problem, plan it, then help in building it one step at a time



## 4. My most important prompts

### Prompt 1
* **Tool:** Claude
* **Prompt:**
```
first lets understand what it is and all once we have understanding then only we move to building
```
* **What came back:** a plain explanation of the business, the problem and the four results.
* **What I did with it:** used it to understand the task before any code.

### Prompt 2
* **Tool:** Claude
* **Prompt:**
```
lets plan and when you explain to me keep it simple and easy to understand

lets plan each key point wothout missing anything 
```
* **What came back:** a file structure, build order and where AI fits.

### Prompt 3
* **Tool:** Claude
* **Prompt:**
```
now we start building go step by step from very beginning to end, when you give code only give full file when its new or entirely new thing, if we have to do any small edit give what to replace with what, no need to give entire file for small changes.
```
* **What came back:** small steps, each with something to run and check.

## 5. Where the AI was wrong

| What the AI gave me | What was wrong | How I noticed | What I did |
|---|---|---|---|
| Spam rule matching the word "unsubscribe" | A real deal email was ignored | Tricky test failed | Matched newsletter wording only |
| Email reader | Crashed on a missing date or unknown character set | Tricky tests crashed | Added fallbacks |
| Injection patterns | Missed a reworded instruction | Tricky test failed | Widened the pattern |
| Summary that removed forwarded text | Lost the revenue figure in mail_3569 | `check.py` showed 37/38 | Kept forwarded text for FW emails |
| First summary prompt | Some summaries did not say who, or kept a disclaimer | Reviewed the summaries with the AI | Improved the prompt |

## 6. Who did what

| Part of the project | Mostly AI, mostly me, or both | Can I explain it and change it without AI? |
|---|---|---|
| Reading the input files | Me | yes |
| Main logic | Both | yes |
| Prompts inside the program | Both | partly |
| Tests | Mostly AI | partly |
| Documentation | Both | yes |

## 7. Looking back

* **The one decision I made against the AI's advice, and why:** AI wanted to stop even when 2 emails were not passing test simply because time was short, but i pushed and fixed it because i don't like my product with errors and problems!!
* **What I would do next with one more day:** I would have added a webpage to display results in nicer way!!