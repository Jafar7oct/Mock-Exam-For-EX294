<img width="622" height="529" alt="image" src="https://github.com/user-attachments/assets/b5a2215d-1b86-421e-8775-3bb97b2e51ad" />



# 🧪 EX294 Practice Lab

**Your own Ansible mock exam environment!**

Practice for the EX294 exam using a complete lab environment with:

- 🖥️ 1 Control Node
- 🖥️ 5 Managed Nodes
- 🌐 1 Content Server
- 📝 Exam questions and automatic grading

The lab uses **Rocky Linux 9**, a free RHEL-compatible distribution that provides the packages needed for this practice exam.

---

## 📋 Requirements

Make sure your computer has:

- 🐳 Docker with Docker Compose v2
- 💻 x86_64 architecture
- 💾 At least 10 GB of free disk space
- 🧠 At least 4 GB of free RAM
- 🌍 Internet connection

**Windows users:** Install Docker Desktop with WSL2. Run commands from WSL or PowerShell.

---

## 🚀 1. Build and Start the Lab

Open a terminal in the project directory and run:

```bash
docker compose build
docker compose up -d
docker compose ps
```

✅ **Check:** All 7 containers should show `Up`.

---

## 🧪 2. Test the Lab (Recommended)

Run the automatic test to make sure everything works:

```bash
docker compose exec -u greg control lab-selftest
```

The test will:
- Run all exam tasks.
- Check the lab environment.
- Grade your results.

🎯 **Expected score: 300 / 300**

### 🔄 Reset the Lab

After the test, reset the environment to start with a clean exam:

```bash
docker compose down
docker volume rm ex294_greg-home
docker compose up -d
```

---

## 🎓 3. Start Your Exam

Connect to the Control Node using one of these methods.

### Option 1: SSH

```bash
ssh -p 2222 greg@localhost
```

🔑 Password: `redhat`

### Option 2: Docker Terminal

```bash
docker compose exec -u greg control bash -l
```

### 🛠️ Useful Commands

Run these commands on the Control Node:

| Command | Description |
|---|---|
| `exam` | Display all exam questions |
| `exam 9` | Display task 9 only |
| `exam start` | Start the 4-hour timer |
| `exam time` | Check remaining time |
| `grade` | Grade all exam tasks |
| `grade 7 12` | Grade tasks 7 and 12 |
| `grade --history` | View previous scores |

### 📊 Exam Scoring

- Total score: **300 points**
- Passing score: **210 points**
- Exam duration: **4 hours**

📁 Grading reports are saved in:

```text
/home/greg/grades
```

**Note:** Grading task 9 runs your `lv.yml` playbook again.

---

## 🔄 4. Test on Fresh Managed Nodes

Your playbooks should work on clean machines, not just the original lab nodes.

This step replaces all five Managed Nodes but keeps your work on the Control Node.

### Step 1: On Your Computer

```bash
docker compose up -d --force-recreate --no-deps node1 node2 node3 node4 node5
```

### Step 2: On the Control Node

```bash
grade --run-all
```

This command will:

1. Run all playbooks in exam order.
2. Apply your configurations to the fresh nodes.
3. Grade the results.

✅ **This is your final test before exam day!**

---

## ⏹️ 5. Stop, Resume or Delete the Lab

| Action | Command |
|---|---|
| ⏸️ Stop the lab | `docker compose stop` |
| ▶️ Resume the lab | `docker compose start` |
| 🔄 Reset the exam | Run the reset commands from Step 2 |
| 🗑️ Delete everything | `docker compose down -v --rmi local` |

**⚠️ Important:**

`docker compose down` removes packages installed on the Control Node during task 1, but keeps `/home/greg`.

---

## ⚙️ 6. What Is Simulated?

Some features work differently in containers compared to real RHEL machines.

| Feature | Practice Lab | Real Exam |
|---|---|---|
| 💽 LVM | Simulated commands (`lvs`, `vgs`, `lvcreate`). Modules, sizes, errors and exit codes behave like LVM. | Real LVM |
| 🔐 SELinux | Modes and file labels are stored but not enforced. Task 12 grading checks the label. | Fully enforced |
| 💿 Disks and BIOS | Fixed values for vda, vdb and BIOS version. | Real hardware values |
| 📦 ansible-navigator | Real program, without an execution-environment image. `ansible-navigator images` and `podman login` are unavailable. | Runs inside a container; `podman login` may be required |
| 🧩 Collections and Roles | `community.general` 5.5.0 is real. `redhat.insights` is built from public source. `redhat.rhel_system_roles` includes only the `selinux` role. | Red Hat packages |

### 🔒 Security Warning

- Run this lab only on your own computer.
- Containers run with privileged access.
- SSH keys and passwords are public.

---

## 🛠️ 7. Troubleshooting

### ❌ Docker Network Overlap

Error:

```text
Pool overlaps with other one on this address space
```

Another Docker network is using the `172.25.x.x` address range.

Find existing networks:

```bash
docker network ls
```

Remove the conflicting project or clean up unused networks:

```bash
docker network prune
```

### 🔄 A Node Keeps Restarting

Check the node logs:

```bash
docker compose logs node1
```

**Windows users:** Update WSL and restart Docker Desktop:

```powershell
wsl --update
```

### 🌐 Package Downloads Are Slow or Failing

Try another Rocky Linux mirror.

Create a `.env` file next to `docker-compose.yml`:

```env
ROCKY_MIRROR=https://your-mirror/pub/rocky/9
```

Then run:

```bash
docker compose up -d
```

Replace the example URL with a valid Rocky Linux mirror.

### 🔌 Port 2222 Is Already in Use

Open `docker-compose.yml` and change:

```yaml
127.0.0.1:2222:22
```

For example, use port `2223`:

```yaml
127.0.0.1:2223:22
```

Connect using:

```bash
ssh -p 2223 greg@localhost
```

### ⚠️ nftables Warning

You may see this message in the node logs:

```text
kernel lacks nftables features
```

**No action is required.**

This is expected in some container environments. `firewalld` still works and stores your rules. Grading works normally.

---

## 📚 8. Reference Solutions

Reference answers are available in:

```text
solutions/
```

⚠️ **Exam tip:** Don't open the solutions before your first attempt!

Try to solve the tasks yourself, check your score, and review the solutions afterward to understand your mistakes.

---

## 🎯 Final Checklist

Before taking your mock exam, make sure:

- [ ] Docker and Docker Compose are installed.
- [ ] All 7 containers are running.
- [ ] The self-test returns 300 / 300.
- [ ] The lab has been reset.
- [ ] You can connect to the Control Node.
- [ ] You know how to use `exam` and `grade`.
- [ ] Your playbooks work on fresh Managed Nodes.

**🚀 Good luck with your EX294 preparation!**

Practice, troubleshoot, and repeat until you can complete the exam confidently within 4 hours.
