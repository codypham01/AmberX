# 12 — AWS RDS for PostgreSQL and Aurora PostgreSQL

| | P0 single-user | Production multi-tenant | **Universal** | Band |
|---|---:|---:|---:|---|
| Aurora Serverless v2 ([03](03-scorecard.md)) | 74.0 | 83.3 | **74.0** | good |
| RDS for PostgreSQL | 71.0 | 83.0 | **71.0** | good |

**Role in AmberX:** not a P0 choice. It is where to place **silos for enterprise customers** already on AWS, or who need keys they manage themselves (CMK), deep auditing, private networking. Highest security/compliance score on the board (K5 = 10).

## 1. RDS or Aurora

| | RDS for PostgreSQL | Aurora PostgreSQL Serverless v2 |
|---|---|---|
| Model | Fixed instance (e.g. `db.t4g.micro`) | Auto-scales in ACUs, **scale-to-zero** since Nov 2024 |
| Suits | Steady load, predictable price | Spiky load, long idle periods |
| Storage | EBS (gp3), size you choose | Grows automatically, 6 copies across 3 AZs |
| Cost risk | Low — pay per instance-hour | ACUs can spike under load; I/O charges on the Standard configuration |
| Many-tenant silos | One instance per tenant (expensive) or `CREATE DATABASE` inside one instance | Same; scale-to-zero makes idle tenants cheaper |

## 2. Pricing

| Item | Price | Status |
|---|---|---|
| **Free tier for new accounts (from 2025-07-15)** | $100 credit up front + up to $100 more for onboarding tasks = **$200, expiring after 6 months**; RDS draws from this pool | Verified 2026-09-11 |
| Accounts opened before 2025-07-15 | 750 hours/month of `db.t3.micro`/`db.t2.micro` + 20 GB for 12 months | Verified 2026-09-11 |
| RDS `db.t4g.micro` PostgreSQL | ~$0.016/hour in us-east-1 (≈ $11.7/month); higher in Singapore | Reference only |
| Aurora Serverless v2 | ~$0.12/ACU-hour (us-east-1); 0 ACUs when paused → storage only | Reference (price); scale-to-zero verified |
| Storage, excess backup, I/O, data transfer | Billed separately, by region | Reference — use the AWS Pricing Calculator with **ap-southeast-1** |

Always price with the [AWS Pricing Calculator](https://calculator.aws/) set to Singapore before quoting a customer.

## 3. Which cells it fits

| Cell | Fit | Notes |
|---|---|---|
| A — P0 | Poor | No long-term free tier for new accounts; network setup takes effort |
| B — dedicated enterprise | **Excellent** | In the customer's AWS account or a dedicated account per customer; CMK, PrivateLink |
| C — many headhunters | Fine | Pool + RLS; but Neon is cheaper at small scale |
| D — full SaaS | Good for a large pool; expensive for small silos | |

## 4. Pros and cons

| Pros | Cons |
|---|---|
| KMS with CMK, IAM database auth, VPC, CloudTrail | No long-term free tier for new accounts |
| The broadest compliance catalogue | VPC, subnets, security groups, parameter groups to set up |
| PITR up to 35 days, Multi-AZ, read replicas | No branching |
| `pgvector` supported | Encryption at rest **must be chosen at creation** — can't be turned on later for an existing instance |
| Standard Postgres, easy to leave | No Vietnam region; the nearest is Singapore |

## 5. Connecting and integrating

### 5.1 Minimum infrastructure

```text
VPC (ap-southeast-1)
├── Private subnet × 2 (2 AZs)  ──► DB subnet group
│     └── RDS / Aurora  (not public)
├── Security group "db": inbound 5432 ONLY from security group "app"
├── KMS key (CMK) for encryption at rest
└── Secrets Manager: per-role passwords, automatic rotation
```

- **No public access.** The app connects from inside the VPC; operators use a bastion or SSM Session Manager.
- **Encryption at rest with a CMK must be chosen at creation** — enabling it later means snapshot → encrypted copy → restore to a new instance.
- Parameter group: check `rds.force_ssl = 1` (TLS required); enable `pg_stat_statements` via `shared_preload_libraries`.

### 5.2 Terraform example (Aurora Serverless v2)

```hcl
resource "aws_kms_key" "db" {
  description         = "amberx-db-at-rest"
  enable_key_rotation = true
}

resource "aws_rds_cluster" "amberx" {
  cluster_identifier          = "amberx-prod"
  engine                      = "aurora-postgresql"
  engine_mode                 = "provisioned"
  engine_version              = "16.6"          # pick a version that supports scale-to-zero — check AWS docs
  database_name               = "amberx"
  master_username             = "amberx_admin"
  manage_master_user_password = true            # password managed by Secrets Manager
  storage_encrypted           = true
  kms_key_id                  = aws_kms_key.db.arn
  db_subnet_group_name        = aws_db_subnet_group.private.name
  vpc_security_group_ids      = [aws_security_group.db.id]
  backup_retention_period     = 7               # match the erasure policy
  deletion_protection         = true

  serverlessv2_scaling_configuration {
    min_capacity = 0                            # scale-to-zero
    max_capacity = 4
  }
}

resource "aws_rds_cluster_instance" "amberx" {
  cluster_identifier = aws_rds_cluster.amberx.id
  instance_class     = "db.serverless"
  engine             = aws_rds_cluster.amberx.engine
  engine_version     = aws_rds_cluster.amberx.engine_version
}
```

Engine versions and Terraform provider attributes change over time — treat this as a reference skeleton and check current documentation.

### 5.3 Connection string and TLS

```text
postgresql://amberx_app:<password>@amberx-prod.cluster-<id>.ap-southeast-1.rds.amazonaws.com:5432/amberx?sslmode=verify-full&sslrootcert=/etc/ssl/rds/global-bundle.pem
```

- Download the RDS CA bundle: <https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem>
- `verify-full` also checks the hostname — blocks server impersonation.
- Aurora has a writer endpoint (`cluster-…`) and a reader endpoint (`cluster-ro-…`); writes go to the writer endpoint.

### 5.4 Pooling

| Approach | When |
|---|---|
| In-app pool (`pg.Pool`, `psycopg_pool`) | Default; enough for a few app instances |
| **RDS Proxy** | Many app instances/serverless functions opening many connections. Note: RDS Proxy may "pin" a connection when it detects session-state changes — test its behaviour with `set_config(…, true)` inside transactions before relying on it |
| Self-run PgBouncer | When you need full control of pooling mode |

### 5.5 Authentication

- Default: per-role passwords in Secrets Manager with automatic rotation.
- Optional: **IAM database authentication** — the app obtains short-lived tokens with its IAM role, no stored password. Suits enterprise customers who forbid long-lived passwords.

### 5.6 pgvector

```sql
CREATE EXTENSION IF NOT EXISTS vector;
SELECT extversion FROM pg_extension WHERE extname = 'vector';
```

The pgvector version follows the engine version — pick an engine new enough for pgvector ≥ 0.8.

## 6. Backup and restore

| Included | Notes |
|---|---|
| Automated backups + PITR, 1–35 days | Choose days = erasure policy ([04 §5.3](04-postgres-implementation-guide.md#53-a-limitation-to-know-backups-still-hold-wrapped-deks)) |
| Manual snapshots | **Never expire on their own** — delete them, or they keep erased data forever |
| Cross-region snapshot copy | Only when a customer requires cross-region DR — mind data-transfer law ([60](60-compliance-and-data-residency.md)) |
| AWS Backup | Central management of backup retention policies |

## 7. Roadmap within AmberX

| Situation | How to use AWS |
|---|---|
| P0, P1 | Don't — Neon is cheaper and faster |
| First enterprise customer on AWS | Silo: Aurora Serverless v2 (min 0 ACU) in a dedicated account, same AmberX schema. The migration runner treats it like any other database |
| Several enterprise customers on AWS | One cluster, one `CREATE DATABASE` per customer (silo within a shared instance) — cheaper than separate instances, still separable later |
| Moving the whole SaaS to AWS | Logical replication Neon → Aurora, cutover in minutes ([50](50-migration-and-exit-paths.md)) |

## 8. Checklist for building a customer silo

- [ ] Dedicated account/VPC, private subnets, no public access
- [ ] CMK (the customer's, if the contract requires), `storage_encrypted = true` at creation
- [ ] `rds.force_ssl = 1`, app uses `sslmode=verify-full`
- [ ] Secrets Manager + rotation, or IAM auth
- [ ] `backup_retention_period` matches the erasure policy; a process for deleting manual snapshots
- [ ] Run AmberX migrations + RLS/invariant tests
- [ ] Add the database to `tenant_directory` ([01 §4.1](01-tenancy-and-user-models.md#41-tenant-routing-once-hybrid-exists))
- [ ] CloudTrail + alerts on unusual database logins

## 9. Sources

- AWS — Free Tier changes from July 2025: <https://aws.amazon.com/about-aws/whats-new/2025/07/aws-free-tier-credits-month-free-plan/> (verified 2026-09-11)
- AWS — Aurora Serverless v2 scale-to-zero: <https://aws.amazon.com/about-aws/whats-new/2024/11/amazon-aurora-serverless-v2-scaling-zero-capacity> (verified 2026-09-11)
- AWS Pricing Calculator: <https://calculator.aws/>
- AWS Database Blog — RLS for multi-tenancy: <https://aws.amazon.com/blogs/database/multi-tenant-data-isolation-with-postgresql-row-level-security>
