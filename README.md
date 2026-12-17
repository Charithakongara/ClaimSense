# ClaimSense
ClaimSense is a memory-powered pre-submission claim review assistant for hospital billing and revenue-cycle teams. Before a claim is submitted to an insurer, the agent checks the available claim packet against the policy or payer requirements supplied by the user, then recalls relevant historical rejection and resolution experience

##PROJECT STRUCTURE

ClaimSense/
│
├── backend/                  # YOUR WORK
│   ├── main.py               # FastAPI application
│   ├── database.py           # SQLite connection
│   ├── models.py             # Data structures
│   ├── schemas.py            # API request/response formats
│   ├── routes/
│   │   ├── claims.py         # Claim review APIs
│   │   └── feedback.py       # Feedback API
│   ├── services/
│   │   ├── hindsight.py      # Memory retention and recall
│   │   ├── agent.py          # AI reasoning
│   │   └── claim_review.py   # Claim checking logic
│   └── requirements.txt
│
├── frontend/                 # TEAMMATE'S WORK
│   ├── src/
│   ├── public/
│   └── package.json
│
├── data/
│   └── synthetic_cases.json
│
├── docs/
│   └── API_CONTRACT.md
│
├── .gitignore
└── README.md
