# Day 34 – Decision Tree Logic

```mermaid
flowchart TD
 A[Receive candidate answer] --> B[Analyze answer]
 B --> C{Follow-up limit reached?}
 C -- Yes --> D[Mark insufficient evidence]
 C -- No --> E{Empty, vague or generic?}
 E -- Yes --> F[Clarification]
 E -- No --> G{Simple or missing details?}
 G -- Yes --> H{Concrete example present?}
 H -- No --> I[Example-based prompt]
 H -- Yes --> J[Deepening prompt]
 G -- No --> K{Detailed with action evidence?}
 K -- Yes --> L[Scenario-based prompt]
 K -- No --> M{Example or outcome missing?}
 M -- Yes --> I or J
 M -- No --> N[Evaluate answer]
 F --> O[Repetition guard]
 I --> O
 J --> O
 L --> O
 O --> P{Prompt too similar to earlier prompt?}
 P -- Yes --> Q[Try unused trigger]
 Q --> R{Alternative available?}
 R -- No --> N
 R -- Yes --> S[Present follow-up and update state]
 P -- No --> S
 S --> T[Capture follow-up answer]
 T --> B
```

## Priority
1. Enforce maximum follow-ups (default 2).
2. Clarify empty, vague, or generic responses.
3. Request an example when evidence is absent.
4. Deepen answers missing actions/outcomes.
5. Ask a scenario probe for detailed, action-rich answers.
6. Never repeat a prompt; if no distinct alternative exists, proceed to evaluation.

The brief's “confident responses” is implemented as detailed, evidence-rich responses being eligible for a scenario probe. The module does not infer psychological confidence from text or voice.
