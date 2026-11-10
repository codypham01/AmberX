# 13 — Self-hosted Postgres

| | P0 single-user | Production multi-tenant | **Universal** | Band |
|---|---:|---:|---:|---|
| Score ([03](03-scorecard.md)) | 74.0 | 77.1 | **74.0** | good |

**Role in AmberX:** two specific cases — (1) a customer requires **data inside Vietnam** or on their own infrastructure (cell B), and (2) you want near-zero infrastructure cost and accept running it yourself. Total control (K2, K6, K11 = 10), in exchange for owning all of operations (K9 = 2).

## 1. Three places to run it

| Where | Cost | Suits | Main risk |
|---|---|---|---|
| **Oracle Cloud Always Free** | $0 | Experiments, personal P0 | Halved in 2026; idle instances can be reclaimed; ARM capacity often unavailable when creating instances |
| **Paid VPS** (Singapore or Vietnam) | A few to a few tens of USD/month for 2 vCPU / 4 GB (reference only) | Serious P0–P1, customers needing data in Vietnam | One machine = one point of failure, unless you add a replica |
| **The customer's infrastructure** (on-prem / their own cloud) | Customer pays | Cell B — enterprises, banks, government bodies | You depend on the customer's operations processes |

### 1.1 Oracle Always Free — 2026 status

| Item | Before | Now (per Oracle's 2026 documentation) |
|---|---|---|
| Ampere A1 (ARM) | 4 OCPU / 24 GB RAM (3,000 OCPU-hours + 18,000 GB-hours/month) | **2 OCPU / 12 GB RAM** (1,500 OCPU-hours + 9,000 GB-hours/month) |
| AMD micro | 2 × (1/8 OCPU, 1 GB) | Unchanged |
| Block + boot storage | 200 GB | Unchanged |
| Instances above the new limit | — | Shut down until resized; enforcement inconsistent |

Source: TerminalBytes (2026), summarising changes to Oracle's documentation; **Oracle issued almost no official notice**. Check Oracle's Always Free page before relying on it.

**Lesson:** this documentation (and the earlier advice) previously described Oracle Always Free as "free forever by contract". Wrong — it is a provider policy that can change unilaterally, and just did. Treat every free tier as **able to disappear**, and plan an exit (independent backups — [§5](#5-backup-and-pitr)).

2 OCPU / 12 GB is still enough for AmberX's Postgres at single-user scale. But Oracle can **reclaim instances it considers idle** (sustained low CPU/network/memory) — a single-user database that idles most of the time is an easy candidate.

## 2. Which cells it fits

| Cell | Fit | Notes |
|---|---|---|
| A — P0 | Acceptable | Cheap, but operations work for one person who should be focused on building the product |
| B — dedicated enterprise | **Excellent** when the customer needs data in Vietnam or on-prem | Same schema, on the customer's machines |
| C, D — SaaS | Workable, but operations effort grows with tenant count | Only with a dedicated operator |

## 3. Minimum architecture

```text
VM (Ubuntu LTS, LUKS-encrypted disk)
├── PostgreSQL 17 (from the PGDG repository) + pgvector
├── pgBackRest ──► object storage (R2 / Garage) — continuous WAL + periodic full backups
├── Firewall: 5432 open only to the app's IP/private network; SSH by key only
└── Monitoring: disk usage, connections, replication lag, age of the latest backup
```

**Production: install Postgres directly on the VM** (PGDG packages), not in Docker — pgBackRest, major-version upgrades and kernel tuning are all simpler. **Dev: Docker** (below) to match production without installing anything.

## 4. Installation

### 4.1 Dev with Docker Compose

```yaml
services:
  postgres:
    image: pgvector/pgvector:pg17
    restart: unless-stopped
    environment:
      POSTGRES_DB: amberx
      POSTGRES_USER: amberx_admin
      POSTGRES_PASSWORD_FILE: /run/secrets/pg_admin_password
    secrets: [pg_admin_password]
    command:
      - postgres
      - -c
      - password_encryption=scram-sha-256
      - -c
      - shared_preload_libraries=pg_stat_statements
      - -c
      - log_statement=ddl          # NOT 'all' — that would write PII values into logs (PRO-5)
    volumes:
      - pgdata:/var/lib/postgresql/data
    ports:
      - "127.0.0.1:5432:5432"      # listen on the local machine only
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U amberx_admin -d amberx"]
      interval: 10s
      timeout: 5s
      retries: 5

secrets:
  pg_admin_password:
    file: ./secrets/pg_admin_password.txt   # add to .gitignore

volumes:
  pgdata:
```

Dev holds synthetic data only (`ENV-1`).

### 4.2 Production on a VM

```bash
# Official PGDG repository
sudo apt-get install -y postgresql-common
sudo /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh -y
sudo apt-get install -y postgresql-17 postgresql-17-pgvector pgbackrest
```

Key `postgresql.conf` settings:

| Setting | Value | Why |
|---|---|---|
| `listen_addresses` | The VM's private IP | Never listen on a public IP |
| `ssl` | `on` (+ certificate) | `K-1` — encryption in transit |
| `password_encryption` | `scram-sha-256` | Not md5 |
| `shared_preload_libraries` | `pg_stat_statements` | Find slow queries |
| `log_statement` | `ddl` | Record schema changes, **never** statements carrying PII values |
| `log_min_duration_statement` | e.g. `1000` | Log slow queries — note that queries with inline values can still leak them; use prepared statements so logs show only `$1` |
| `archive_mode`, `archive_command` | `on`, `pgbackrest --stanza=amberx archive-push %p` | PITR |

`pg_hba.conf` — TLS connections only, from the app network only:

```text
# TYPE   DATABASE  USER            ADDRESS          METHOD
hostssl  amberx    all             10.0.1.0/24      scram-sha-256
local    all       postgres                         peer
```

**Encryption at rest (`K-1`, M3):** Postgres doesn't encrypt its data files itself — use disk encryption (LUKS) for the volume holding `/var/lib/postgresql`. Combined with app-level C1 encryption ([04 §5](04-postgres-implementation-guide.md#5-identity-store-c1-and-encryption)), this meets the requirement.

## 5. Backup and PITR

pgBackRest ships WAL continuously + periodic full backups to encrypted object storage:

```ini
# /etc/pgbackrest/pgbackrest.conf
[global]
repo1-type=s3
repo1-s3-endpoint=<account-id>.r2.cloudflarestorage.com
repo1-s3-bucket=amberx-pgbackrest
repo1-s3-region=auto
repo1-s3-uri-style=path
repo1-s3-key=<access-key-id>
repo1-s3-key-secret=<secret-access-key>
repo1-path=/amberx
repo1-cipher-type=aes-256-cbc
repo1-cipher-pass=<long-random-passphrase>
repo1-retention-full=2
start-fast=y

[amberx]
pg1-path=/var/lib/postgresql/17/main
```

```bash
sudo -u postgres pgbackrest --stanza=amberx stanza-create
sudo -u postgres pgbackrest --stanza=amberx --type=full backup      # weekly cron
sudo -u postgres pgbackrest --stanza=amberx --type=diff backup      # daily cron
```

- `repo1-retention-full=2` + weekly fulls ≈ 2 weeks of PITR — adjust to match the erasure policy ([04 §5.3](04-postgres-implementation-guide.md#53-a-limitation-to-know-backups-still-hold-wrapped-deks)).
- `repo1-cipher-pass` must not sit readable on the same machine as the backups — keep it in a secret manager.
- Still keep a daily logical `pg_dump` ([10 §6](10-neon.md#6-backup-and-restore)) — easier to restore at a different provider than a physical backup.
- If the customer requires data in Vietnam, backup object storage must be in Vietnam too (Garage on Vietnamese machines or a Vietnamese cloud's object storage) — see [40](40-object-storage.md).

## 6. Routine operations

| Frequency | Task |
|---|---|
| Continuous | Alerts: disk > 80%, last backup > 26 hours old, connections near `max_connections`, Postgres down |
| Weekly | Review `pg_stat_statements` (slow queries), authentication-failure logs |
| Monthly | Restore drill; OS patches (`unattended-upgrades` for security patches); Postgres minor version |
| Yearly | Major-version upgrade (`pg_upgrade` or dump/restore) — before the old version loses support |

Lightweight monitoring: `postgres_exporter` + Prometheus/Grafana; or simpler, Uptime Kuma + a script that alerts on backup age.

Effort estimate: a few hours a month when all is well — far more during incidents, which tend to happen at the least convenient time. That is a real cost even when the infrastructure bill is zero.

## 7. Multi-tenancy on a self-hosted server

| Model | How |
|---|---|
| Pool | One `amberx` database, RLS — exactly as in [04](04-postgres-implementation-guide.md) |
| Light silo | `CREATE DATABASE amberx_tenant_<slug>` on the same server; the migration runner loops over databases |
| Hard silo | A dedicated machine/VM for the customer |

Light silos cost almost nothing extra but share CPU/RAM/disk — one heavy tenant affects the others.

## 8. Checklist

- [ ] VM in Singapore or Vietnam (per data requirements), LUKS-encrypted disk
- [ ] Postgres 17 from PGDG, pgvector ≥ 0.8
- [ ] Private `listen_addresses`, `pg_hba` only `hostssl` + `scram-sha-256`
- [ ] `log_statement = ddl`, no PII values in logs
- [ ] Roles/schemas/RLS per [04](04-postgres-implementation-guide.md)
- [ ] pgBackRest + encryption + retention matching erasure; daily `pg_dump`
- [ ] Alerts for disk, backup age, Postgres down
- [ ] Firewall, SSH by key only, automatic security patches
- [ ] First restore drill before any real data goes in

## 9. Sources

- TerminalBytes — Oracle Cloud free tier changes 2026: <https://terminalbytes.com/oracle-cloud-free-tier-changes-2026/> (verified 2026-09-11)
- PostgreSQL — apt repository (PGDG): <https://wiki.postgresql.org/wiki/Apt>
- pgBackRest — user guide: <https://pgbackrest.org/user-guide.html>
- pgvector Docker image: <https://hub.docker.com/r/pgvector/pgvector>
