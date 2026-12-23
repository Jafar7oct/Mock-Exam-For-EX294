# EX294 practice lab

Your mock exam as a running lab: one control node, five managed nodes, a content server, and a `grade` command. The nodes run Rocky Linux 9, the free rebuild of RHEL 9, because Red Hat's own container repositories do not include all the packages this exam needs.

You need Docker with Compose v2, an x86_64 machine, about 10 GB of disk, 4 GB of free RAM and internet access. On Windows, use Docker Desktop with WSL2 and run the commands in WSL or PowerShell.

## 1. Build and start

    docker compose build
    docker compose up -d
    docker compose ps

All seven containers must show `Up`.

## 2. Check the lab once (recommended)

This solves the whole exam automatically and grades it. It proves that the lab works on your machine. Expected result: **300 / 300**.

    docker compose exec -u greg control lab-selftest

Then reset, so that you start with an empty exam:

    docker compose down
    docker volume rm ex294_greg-home
    docker compose up -d

## 3. Take the exam

Log in to control (password `redhat`):

    ssh -p 2222 greg@localhost

or, without SSH:

    docker compose exec -u greg control bash -l

| Command on control | What it does |
|---|---|
| `exam` | read the paper (`exam 9` shows only task 9) |
| `exam start`, `exam time` | start the 4-hour clock, see the time left |
| `grade` | grade everything, 300 points, pass mark 210 |
| `grade 7 12` | grade only tasks 7 and 12 |
| `grade --history` | your earlier scores |

Reports are saved in `/home/greg/grades`. To grade task 9, `grade` runs your `lv.yml` one more time.

## 4. The real test: fresh nodes

Your playbooks should also work on clean machines. This replaces the five nodes and keeps your work on control.

On your computer:

    docker compose up -d --force-recreate --no-deps node1 node2 node3 node4 node5

On control:

    grade --run-all

It runs all your playbooks in exam order, then grades the result.

## Stop, continue, delete

| Goal | Command |
|---|---|
| Pause and keep everything | `docker compose stop`, later `docker compose start` |
| New exam from zero | the three reset commands in step 2 |
| Delete everything | `docker compose down -v --rmi local` |

`docker compose down` removes the packages you installed on control (task 1), but keeps `/home/greg`.

## What is simulated

| Part | In this lab | On the real exam |
|---|---|---|
| LVM | The `lvs`, `vgs`, `lvcreate`... commands are stand-ins, because containers share one kernel. Modules, sizes, errors and exit codes behave like LVM. | real LVM |
| SELinux | The mode and file labels are stored, not enforced. `grade` checks the label in task 12, because the real node would answer 403. | enforced |
| Disks and BIOS facts | fixed values for vda, vdb and the BIOS version | real values |
| `ansible-navigator` | the real program, without an execution-environment image, so `ansible-navigator images` and `podman login` are not available | runs in a container; you may need `podman login` first |
| Collections and roles from `classroom` | `community.general` is the real 5.5.0. `redhat.insights` is built from its public source. `redhat.rhel_system_roles` contains only the `selinux` role. | Red Hat's packages |

Run this lab only on your own computer. The nodes are privileged containers, and the SSH keys and passwords are public.

## Problems

**"Pool overlaps with other one on this address space"**: another Docker network uses 172.25.x.x. Find it with `docker network ls`, then remove the project that uses it, or run `docker network prune`.

**A node keeps restarting**: run `docker compose logs node1`. On Windows, run `wsl --update`, restart Docker Desktop, and try again.

**Package downloads are slow or fail**: use another Rocky mirror. Create a file `.env` next to `docker-compose.yml` with one line, then run `docker compose up -d`:

    ROCKY_MIRROR=https://your-mirror/pub/rocky/9

**Port 2222 is in use**: change `127.0.0.1:2222:22` in `docker-compose.yml`.

**"kernel lacks nftables features" in the node logs**: this is not a problem. firewalld works and stores your rules, and grading is the same.

## Solutions

The reference answers are in the `solutions` folder. Do not open it before your first try.
