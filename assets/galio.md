# ATA: Multi-Tenancy & Security Architecture - Galio

**Date:** 2024-05-22
**Project:** Galio Orchestrator
**Feature:** Hierarchical Organization Support & Federated Security
**Revision:** v1.1.0 (Prototype Phase)

---

## 1. Context & Problem
The system needs to scale from a single-user tool to a centralized hub capable of managing multiple Organizations (`org1`...`orgM`) and their respective Projects (`proj1`...`projN`). A critical requirement is to prevent the central "Root" login server from becoming a single point of failure that could leak sensitive project data (source code, secrets).

## 2. Solution: "Federated Citadel" Model

### 2.1 Hierarchy Data Model
- **Root (Galio Central):** Global administrator. Has oversight of infrastructure health but *not* project data.
- **Organization (Tenant):** A logical boundary. Maps to a dedicated infrastructure slice (e.g., a specific Docker Swarm namespace or a dedicated VM).
- **Project (Workspace):** A specific repository/deployment. Resides inside an Org's storage pool.
- **User:** Can belong to Root or specific Orgs with varying roles (`ORG_ADMIN`, `DEV`).

### 2.2 Security & Isolation Architecture

To mitigate data leaks, we decouple **Authentication** from **Data Storage**:

1.  **Central Identity Provider (Galio Root):**
    *   Authenticates users.
    *   Stores routing tables (Which Org is on which Node?).
    *   **NO** storage of SSH keys for repo access or env vars.

2.  **Organization Nodes (The "Citadels"):**
    *   Isolated Docker environments (or MicroVMs/Firecracker).
    *   **Data Residency:** Source code and BTRFS snapshots live here.
    *   **Secret Management:** HashiCorp Vault (or similar) runs *inside* the Org Node.
    *   **Encryption:** The BTRFS volume is LUKS encrypted. The key is only available when an Org Admin initiates a session.

3.  **PGP "Envelope" Protocol (Draft):**
    *   Root Server does not know Org Secrets.
    *   When Root commands an Org Node (e.g., "Spawn Project"), it signs the command with PGP.
    *   The Org Node verifies the signature.
    *   The Org Node decrypts its own local secrets to execute the task.

### 3. Prototype Implementation Registry (v1.1)

This section details the exact code modifications required to replicate the current state.

#### 3.1 Data Structures (`types.ts`)
- **New Enums:** `UserRole` (`ROOT`, `ORG_ADMIN`, `DEV`).
- **New Interfaces:**
    - `Organization`: `{ id, name, plan, dockerNamespace }`.
    - `Project`: `{ id, orgId, name, description, btrfsPath, category, defaultPrompt }`.
- **Modified Interfaces:**
    - `User`: Added `orgId?` and `accessibleProjects: string[]`.
    - `SystemSettings`: Added `instanceType: 'ROOT_HUB' | 'ORG_NODE'`.

#### 3.2 Mock Data Injection (`constants.ts`)
- **Organizations:** Added `Acme Corp` (Enterprise) and `Cyberdyne Systems` (Free).
- **Projects:**
    - `Legacy Backend` (Microservice).
    - `NextGen Landing` (Landing Page) -> Includes `defaultPrompt` for auto-orchestration.
- **Users:**
    - `galio_root`: Root Admin.
    - `admin@acme`: Organization Admin (Access to all Org projects).
    - `user1@acme`: Developer (Scoped access to `NextGen Landing` only).

#### 3.3 Component Logic Changes

**A. Authentication (`LoginPage.tsx`)**
- **Context Switcher:** Added logic to toggle login context between `ROOT` (System Admin) and `ORG` (Project Work).
- **User Filtering:** Users displayed in the mock list are filtered based on the selected context.

**B. Global State (`App.tsx`)**
- **State:** Added `currentUser` (User object) and `currentProject` (Project object).
- **Routing:** Passes `currentProject` down to `DashboardView` -> `ProjectOrchestrator`.
- **Logic:** Auto-selects the first accessible project upon login for DEV roles to streamline UX.

**C. Layout & Navigation (`Layout.tsx`)**
- **Header:** Updated breadcrumbs to show `GALIO / {Org Name} / {Project Name}` based on role.
- **Sidebar:** Added a "Project Switcher" pop-up visible on hover over the User Avatar, listing only `accessibleProjects`.

**D. Configuration (`SettingsPanel.tsx`)**
- **RBAC:**
    - `System Infrastructure` tab is **hidden** if `currentUser.role !== ROOT`.
    - `Organization` tab is **visible** only for `ROOT` or `ORG_ADMIN`.
- **Context Awareness:** Added `Project Scope` tab displaying settings specific to the currently selected project (e.g., BTRFS policy, Git Repo).

**E. Orchestration (`ProjectOrchestrator.tsx`)**
- **Auto-Prompting:** `useEffect` hook monitors `currentProject`. If `defaultPrompt` exists, it pre-fills the Agent input field.
- **Mock Execution:** logic updated to simulate "Galio Context: NextGen Landing".

## 4. Replication Instructions for Agent

To restore this state in a new environment:

1.  **Apply Type Definitions:** Copy the updated `types.ts` to define the schema.
2.  **Hydrate Constants:** Copy `constants.ts` to ensure the mock relationship (Org -> Project -> User) exists.
3.  **Scaffold Components:**
    - Create `LoginPage.tsx` with the dual-context switch.
    - Create `Layout.tsx` with the project-switcher logic.
    - Create `SettingsPanel.tsx` with conditional rendering based on `UserRole`.
4.  **Wire App.tsx:** Ensure `App.tsx` holds the source of truth for `User` and `Project` and passes setters to `Layout` and `LoginPage`.

## 5. Next Steps (Roadmap)
- **Backend:** Implement the Python Daemon to actually talk to Docker Socket and BTRFS.
- **MCP Integration:** Standardize Model Context Protocol tools for the agent.
- **PGP Encryption:** Implement client-side PGP key generation in `SettingsPanel`.

---
**End of Log**
