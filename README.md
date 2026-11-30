<div align="center">

![Addan Abdullah — Software Engineer; Agent & Workflow Automation Engineer](./assets/hero.svg)

**Software Engineer**  
**Agent & Workflow Automation Engineer**

[![GitHub](https://img.shields.io/badge/GitHub-AA--Siddiqui-404040?style=for-the-badge&logo=github&logoColor=white)](https://github.com/AA-Siddiqui)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Addan%20Abdullah-404040?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/addan-abdullah)
[![LeetCode](https://img.shields.io/badge/LeetCode-addanabdullahsiddiqui-FFA116?style=for-the-badge&logo=leetcode&logoColor=white)](https://leetcode.com/u/addanabdullahsiddiqui)

</div>

## Hello, I'm Addan

I build agents and automation workflows that research, retrieve context, draft responses, and carry tasks through multiple services. My work covers tool integrations, durable background jobs, human approval, and the interfaces people use to oversee execution.

### What I build

- **Agents that use tools and external services:** mailbox integrations in [OneMail](#onemail), research tools in [Outreach Agent](#outreach-agent), and generation workflows in [eComGear](#ecomgear).
- **Workflows that keep their state:** durable job dispatch in [OneMail](#onemail) and PostgreSQL-backed simulation jobs in [Mirofish](#mirofish).
- **Context for useful responses:** hybrid retrieval in [OneMail](#onemail) and assessment-informed recommendations and mentorship in [IDPicker](#idpicker).
- **Human review and execution tracking:** approval before sending in [OneMail](#onemail), source evidence in [Outreach Agent](#outreach-agent), and reports and replay in [Mirofish](#mirofish).

### Agents and automation workflows

![Featured workflows: OneMail, Outreach Agent, Mirofish, eComGear, and IDPicker](./assets/products.svg)

#### OneMail

**Email ingestion → context retrieval → grounded drafts → human approval → sending**

A self-hosted email agent with mailbox access controls, memory, draft revisions, and approval before a message is sent. Durable jobs, an audit log, and reconciliation for uncertain send outcomes support the workflow. Built with TypeScript, IMAP/SMTP, PostgreSQL with pgvector, and Redis, with an MCP adapter for integration into other applications.

#### Outreach Agent

**Business discovery → company research → contact verification → evidence-backed results**

A research workflow that turns a target audience into business searches, gathers company context, verifies contact information, and returns results with source evidence. Persistent task state, worker leases, retries, and research budgets support longer runs. Built with Rust, PostgreSQL, Crawl4AI, and search, maps, and verification services.

#### Mirofish

**Source material → multi-agent simulation → reports → replay**

Explore possible scenarios through simulations, then inspect the reports and replay what happened. The application combines a React and TypeScript interface, an Express API, PostgreSQL-backed workers, object storage, and a dedicated report-rendering service. [Visit Mirofish](https://mirofish.life/).

#### eComGear

**Natural-language request → generation → live preview → refinement → publishing**

A website and app builder that connects an agent runtime to preview and publishing services. Users describe what they want, inspect the generated result, and request changes. Built with React/Vite, Express and TypeScript, Supabase, and separate preview and hosting services. [Visit eComGear](https://www.ecomgear.dev/).

#### IDPicker

**Assessment → personalized recommendations → contextual mentorship → advisor follow-up**

An education and career platform connecting students, advisors, and parents. Assessment data informs university and career recommendations and AI mentor conversations, while role-based panels support the surrounding guidance workflow. Built with Next.js, Django REST Framework, FastAPI, and PostgreSQL. [Visit IDPicker](https://idpicker.com/).

### Tools by purpose

| Area | Technologies |
| :-- | :-- |
| Agent interfaces and integrations | MCP, REST APIs, IMAP/SMTP, model APIs |
| Workflow execution | TypeScript, Node.js, Rust, Python, Redis, PostgreSQL-backed jobs |
| Data and retrieval | PostgreSQL, pgvector, S3-compatible object storage |
| User and review interfaces | React, Next.js, Vite, Flutter |
| APIs and deployment | Express, NestJS, Django, FastAPI, Docker |

### Supporting projects and earlier work

| Project | Purpose and technology |
| :-- | :-- |
| [**BuildWeaver**](https://github.com/AA-Siddiqui/BuildWeaver) | Visual app builder with a React editor, NestJS API, shared code-generation packages, PostgreSQL, and Redis. |
| **OneNET** | Cross-platform connection management using Flutter/Dart and sing-box. |
| [**University Management System**](https://github.com/AA-Siddiqui/Mobile-Application-Development-Project-S25) | Academic workflows across Flutter, Next.js, NestJS, and MySQL. |
| [**Employee Management App**](https://github.com/AA-Siddiqui/Employee-Management-App-Semester-Project) | Flutter and Hive application for employee records, editing, and date validation. |
| [**SpellChecker**](https://github.com/AA-Siddiqui/SpellChecker) | C++ text editor with trie-based spelling support and rope-based text handling. |
| [**Library Management System**](https://github.com/AA-Siddiqui/LibraryManagementSystem) | Java Swing application for library users and books with Microsoft SQL Server. |

### Activity, in pictures

![GitHub contribution calendar — refreshed daily](./assets/contributions.svg)

![Primary languages across owned repositories — refreshed daily](./assets/languages.svg)

<div align="center">

**Problem solving on LeetCode**

[![Addan's LeetCode statistics](https://leetcard.jacoblin.cool/addanabdullahsiddiqui?theme=dark&ext=heatmap&border=0)](https://leetcode.com/u/addanabdullahsiddiqui)

</div>


<div align="center"><sub>The contribution and language charts refresh daily through GitHub Actions; each chart shows its update date and data scope. The LeetCode card updates through a third-party image service.</sub></div>
