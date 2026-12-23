# EX294 practice exam

Time: 4 hours. Total: 300 points. Pass: 210.

## Systems

| Host | IP | Role |
|---|---|---|
| control.lab.example.com | 172.25.250.254 | Ansible control node |
| content / classroom / materials | 172.25.250.253 | Repositories and files |
| node1.lab.example.com | 172.25.250.9 | managed node |
| node2.lab.example.com | 172.25.250.10 | managed node |
| node3.lab.example.com | 172.25.250.11 | managed node |
| node4.lab.example.com | 172.25.250.12 | managed node |
| node5.lab.example.com | 172.25.250.13 | managed node |

- Work as user `greg` on control. SSH keys and password-less sudo are ready on every node.
- Unless a task says otherwise, put all your work in `/home/greg/ansible`.
- Your playbooks must work when someone else runs them on fresh nodes.

## 1. Install and configure Ansible (20 points)

Install and configure Ansible on the control node:

- Install the required packages.
- Create a static inventory file `/home/greg/ansible/inventory` so that:
  - node1 is a member of the `dev` host group
  - node2 is a member of the `test` host group
  - node3 and node4 are members of the `prod` host group
  - node5 is a member of the `balancers` host group
  - the `prod` group is a member of the `webservers` host group
- Create a configuration file `/home/greg/ansible/ansible.cfg` so that:
  - the inventory file is `/home/greg/ansible/inventory`
  - the default roles directory is `/home/greg/ansible/roles`
  - the default collections directory is `/home/greg/ansible/mycollection`

## 2. Create yum repositories (20 points)

Create the playbook `/home/greg/ansible/yum_repo.yml`. It creates these repositories on every managed node:

| | Repository 1 | Repository 2 |
|---|---|---|
| Name | `EX294_BASE` | `EX294_STREAM` |
| Description | `EX294 base software` | `EX294 stream software` |
| Base URL | `http://content/rhel9.0/x86_64/dvd/BaseOS` | `http://content/rhel9.0/x86_64/dvd/AppStream` |

For both repositories:

- GPG signature checking is enabled
- the GPG key URL is `http://content/rhel9.0/x86_64/dvd/RPM-GPG-KEY-redhat-release`
- the repository is enabled

## 3. Install packages (15 points)

Create the playbook `/home/greg/ansible/packages.yml` that:

- installs the `php` and `mariadb` packages on hosts in the `dev`, `test` and `prod` groups
- installs the `RPM Development Tools` package group on hosts in the `dev` group
- updates all packages to the latest version on hosts in the `dev` group

## 4. Use a role (15 points)

Create the playbook `/home/greg/ansible/selinux.yml` that:

- runs on all managed nodes
- uses the `selinux` system role
- configures the SELinux policy as `targeted`
- sets the SELinux state to `enforcing`

## 5. Install collections (10 points)

Install these collections from `http://classroom/materials/` on control:

- `redhat-insights-1.0.7.tar.gz`
- `community-general-5.5.0.tar.gz`
- `redhat-rhel_system_roles-1.19.3.tar.gz`

They must be installed in `/home/greg/ansible/mycollection`.

## 6. Install roles with Ansible Galaxy (15 points)

Use a requirements file `/home/greg/ansible/roles/requirements.yml` to install these roles in `/home/greg/ansible/roles`:

- `http://classroom/materials/haproxy.tar`, with the role name `balancer`
- `http://classroom/materials/phpinfo.tar`, with the role name `phpinfo`

## 7. Create and use a role (25 points)

Create a role called `apache` in `/home/greg/ansible/roles`:

- the `httpd` package is installed, and the service is started and enabled at boot
- the firewall is enabled and running, with a rule that allows access to the web server
- a template file `index.html.j2` creates `/var/www/html/index.html` with this output:

      Welcome to HOSTNAME on IPADDRESS

  HOSTNAME is the fully qualified domain name of the managed node, and IPADDRESS is its IP address.

Create the playbook `/home/greg/ansible/apache.yml` that uses this role on hosts in the `webservers` group.

## 8. Use roles from Ansible Galaxy (25 points)

Create the playbook `/home/greg/ansible/roles.yml`:

- One play runs on hosts in the `balancers` group and uses the `balancer` role.
  - The role balances web requests between the hosts in the `webservers` group.
  - `http://172.25.250.13` shows `Welcome to node3.lab.example.com on 172.25.250.11`.
  - Reloading shows the other server: `Welcome to node4.lab.example.com on 172.25.250.12`.
- One play runs on hosts in the `webservers` group and uses the `phpinfo` role.
  - `/hello.php` on each host shows `Hello PHP World from FQDN`, plus details of the PHP configuration.
  - Example: `http://172.25.250.11/hello.php` shows `Hello PHP World from node3.lab.example.com`.

## 9. Create a logical volume (25 points)

Create the playbook `/home/greg/ansible/lv.yml`. It runs on all managed nodes and:

- creates a logical volume:
  - in the `research` volume group
  - with the name `data`
  - with a size of 1500 MiB
- formats it with the `ext4` file system
- if that size cannot be created, shows the message `Could not create logical volume of that size` and uses 800 MiB instead
- if the volume group `research` does not exist, shows the message `Volume group does not exist`
- does **not** mount the logical volume

## 10. Generate a hosts file (15 points)

- Download `http://classroom/materials/hosts.j2` to `/home/greg/ansible`.
- Complete the template so that it generates one line for each inventory host, in the format of `/etc/hosts`.
- Download `http://classroom/materials/hosts.yml` to `/home/greg/ansible`. It uses the template to create `/etc/myhosts` on hosts in the `dev` group. Do not change this playbook.

After you run it, `/etc/myhosts` on the `dev` hosts contains (node order is not important):

    127.0.0.1 localhost localhost.localdomain localhost4 localhost4.localdomain4
    ::1 localhost localhost.localdomain localhost6 localhost6.localdomain6
    172.25.250.9 node1.lab.example.com node1
    172.25.250.10 node2.lab.example.com node2
    172.25.250.11 node3.lab.example.com node3
    172.25.250.12 node4.lab.example.com node4
    172.25.250.13 node5.lab.example.com node5

## 11. Modify file content (15 points)

Create the playbook `/home/greg/ansible/issue.yml`. It runs on all inventory hosts and replaces the content of `/etc/issue` with one line:

- `dev` hosts: `Development`
- `test` hosts: `Test`
- `prod` hosts: `Production`

## 12. Create a web content directory (20 points)

Create the playbook `/home/greg/ansible/webcontent.yml` for hosts in the `dev` group:

- Create the directory `/webdev`:
  - it is owned by the `webdev` group
  - regular permissions: owner read+write+execute, group read+write+execute, other read+execute
  - special permission: set group ID
- Create a symbolic link from `/var/www/html/webdev` to `/webdev`.
- Create `/webdev/index.html` with one line of text: `Development`.
- `http://172.25.250.9/webdev/` shows `Development`. SELinux is enforcing.

## 13. Generate a hardware report (20 points)

Create the playbook `/home/greg/ansible/hwreport.yml`. It creates `/root/hwreport.txt` on all managed nodes with:

- inventory host name
- total memory in MB
- BIOS version
- size of disk device vda
- size of disk device vdb

Each line contains one `KEY=value` pair. Your playbook should:

- download `http://classroom/materials/hwreport.empty` and save it as `/root/hwreport.txt`
- change the file so that it has the correct values
- use the value `NONE` when a hardware item does not exist

## 14. Create a password vault (15 points)

- The vault is `/home/greg/ansible/locker.yml`. It contains two variables:
  - `pw_developer` with the value `Imadev`
  - `pw_manager` with the value `Imamgr`
- The vault password is `whenyouwishuponastar`.
- The vault password is stored in `/home/greg/ansible/secret.txt`.

## 15. Create user accounts (20 points)

- Download `http://classroom/materials/user_list.yml` to `/home/greg/ansible`.
- Use the vault from task 14 in the playbook `/home/greg/ansible/users.yml`.
- Users with the job `developer`:
  - are created on hosts in the `dev` and `test` groups
  - get the password from `pw_developer`, which expires after 30 days
  - are members of the supplementary group `devops`
- Users with the job `manager`:
  - are created on hosts in the `prod` group
  - get the password from `pw_manager`, which expires after 30 days
  - are members of the supplementary group `opsmgr`
- Passwords use the SHA512 hash format.
- The playbook works with the vault password file `/home/greg/ansible/secret.txt`.

## 16. Rekey a vault (10 points)

- Download `http://classroom/materials/salaries.yml` to `/home/greg/ansible`.
- The current vault password is `insecure4sure`.
- The new vault password is `bbe2de98389b`.
- The vault stays encrypted, with the new password.

## 17. Configure a cron job (15 points)

Create the playbook `/home/greg/ansible/cron.yml` for hosts in the `dev` group. It creates a cron job for the user `natasha` that runs every 2 minutes and executes `logger "EX294 in progress"`.
