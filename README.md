# agent-system

<p align="center">Multi-agent harness with shared tool registry</p>

```mermaid
flowchart TB
    ui["Web chat UI"]
    api["HTTP API gateway<br/>threads · idempotency · quotas"]
    ui -.-> api

    subgraph core["Orchestration graph · checkpointer on top level"]
        sup["Supervisor<br/>roles as tools · final message only"]
        audit["Audit log"]
        sup --> audit
    end

    api --> sup

    subgraph res["researcher role"]
        router["router"] --> plan["plan"]
        plan --> retrieve["retrieve<br/>abstain on no-hit"]
        retrieve --> report["report<br/>cited draft"]
        report --> gate{"quality gate"}
        gate -->|"fail"| revise["revise"]
        revise --> gate
        gate -->|"pass"| finalize["finalize"]
        gate -->|"limit"| fallback["fallback: abstain"]
        fallback --> finalize
    end

    sup --> res

    subgraph data["Postgres + pgvector · single service"]
        ckpt["Checkpoints"]
        biz["Business data · audit"]
        vec["RAG vectors<br/>HNSW · tenant filters · top-k threshold"]
    end

    sup -.-> ckpt
    retrieve -.-> vec

    subgraph mcp["MCP tool servers"]
        docs["docs"]
        dbprev["db preview"]
        sender["sender"]
    end

    res -.-> docs

    subgraph safety["Safety"]
        hitl["Human-in-the-loop executor<br/>interrupt · approve / edit / reject / respond"]
        ret["separate retrieval role"]
    end

    sender -.-> hitl
    vec -.-> ret
    sup -.-> ret

    subgraph ops["Operations"]
        evals["Evals · golden datasets · CI gate"]
        obs["Tracing · token budgets · dashboards"]
        deploy["Containers · CI · Redis"]
        loops["Bounded revision loops · meta-evals"]
    end

    res -.-> evals
    sup -.-> obs
    data -.-> deploy
    evals -.-> loops
```
