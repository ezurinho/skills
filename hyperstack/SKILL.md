---
name: hyperstack
description: Provision GPU VMs on HyperStack via the Infrahub REST API — list resources, import keypairs, create VMs, configure firewall rules, and poll for readiness.
version: 1.0.0
platforms: [linux, macos]
---

# HyperStack GPU VM Provisioning

Provision GPU virtual machines on HyperStack using the Infrahub REST API. Covers the full lifecycle: auth, resource discovery, keypair import, VM creation with public IP, firewall rules, and readiness polling.

## Auth

Get an API key from the HyperStack dashboard (Settings → API Keys). Either export it or pass it inline:

```bash
export HYPERSTACK_API_KEY="<your-uuid-key>"
```

```bash
BASE="https://infrahub-api.nexgencloud.com/v1"
AUTH_HEADER="api_key: $HYPERSTACK_API_KEY"
```

All endpoints live under `$BASE/core/`. Responses are JSON with a `status` boolean and either a data key or an `errors` object.

## Quick reference

```
BASE="https://infrahub-api.nexgencloud.com/v1"
Auth: -H "api_key: <API_KEY>"
```

## Discovery

Before creating a VM, discover available resources **in parallel**:

```bash
# List all GPU flavors across all regions (one-shot)
curl -s "$BASE/core/flavors" -H "api_key: $KEY" | python3 -c "
import json, sys
data = json.loads(sys.stdin.buffer.read())
for env in data.get('data', []):
    region = env['region_name']
    for f in env.get('flavors', []):
        gpu = f.get('gpu', '')
        if gpu:
            stock = 'YES' if f.get('stock_available') else 'NO'
            print(f'{region} | {f[\"name\"]} | GPU={gpu}x{f[\"gpu_count\"]} | RAM={f[\"ram\"]}GB | vCPUs={f[\"cpu\"]} | stock={stock}')
"

# List Ubuntu+CUDA images for a specific region
curl -s "$BASE/core/images?region=CANADA-1" -H "api_key: $KEY" | python3 -c "
import json, sys
data = json.loads(sys.stdin.buffer.read())
for img_group in data.get('images', []):
    for img in img_group.get('images', []):
        name = img.get('name', '')
        if 'ubuntu' in name.lower() and 'cuda' in name.lower():
            print(f'ID={img[\"id\"]} | {name}')
"

# List existing keypairs (check before generating new ones)
curl -s "$BASE/core/keypairs" -H "api_key: $KEY" | python3 -m json.tool
```

**Images endpoint response shape**: The top-level key is `"images"` (NOT `"data"`). Images are nested as `images[] → {type, region_name, images: [{id, name, ...}]}`. The `id` field is on each individual image inside the inner `images` array.

**Keypair reuse**: Always list existing keypairs first. If one exists in the target region AND the matching private key is in `~/.ssh/`, reuse it — skip keypair generation and import. Check with `ssh-keygen -lf ~/.ssh/<key>` and compare fingerprints.

## Keypair import

Generate locally, then import. The field is `environment_name` (string), NOT `environment_id` (integer):

```bash
ssh-keygen -t ed25519 -f ~/.ssh/hyperstack-<name> -N "" -C "<comment>"

curl -s "$BASE/core/keypairs" \
  -H "api_key: $KEY" \
  -H "Content-Type: application/json" \
  -X POST \
  -d '{
    "name": "<keypair-name>",
    "environment_name": "default-NORWAY-1",
    "public_key": "<full-public-key-string>"
  }'
```

## VM creation

The payload uses **name strings** for flavor, image, and keypair — not numeric IDs. The field for requesting a public IP is `assign_floating_ip` (boolean):

```bash
curl -s "$BASE/core/virtual-machines" \
  -H "api_key: $KEY" \
  -H "Content-Type: application/json" \
  -X POST \
  -d '{
    "name": "<vm-name>",
    "environment_name": "default-NORWAY-1",
    "image_name": "Ubuntu Server 24.04 LTS R570 CUDA 12.8 with Docker",
    "flavor_name": "n3-RTX-A4000x1",
    "key_name": "<keypair-name>",
    "count": 1,
    "assign_floating_ip": true
  }'
```

### Common field-name pitfalls

| Wrong (rejected) | Correct |
|---|---|
| `flavor_id` | `flavor_name` |
| `keypair_name` | `key_name` |
| `enable_public_ip` | `assign_floating_ip` |
| `assign_public_ip` | `assign_floating_ip` |
| `environment_id` (on keypair import) | `environment_name` |

The API rejects unknown fields with `"Unknown field."` — it does not silently ignore them.

## Firewall rules

SSH is not open by default. New VMs get only egress rules. **Firewall rules can only be added when the VM is ACTIVE** — calling the endpoint during CREATING or BUILD returns `"The VM is not suitable for this operation"`. Add the rule in the same step as the readiness poll (see Polling for readiness below).

Add an ingress rule for port 22:

```bash
curl -s "$BASE/core/virtual-machines/<VM_ID>/sg-rules" \
  -H "api_key: $KEY" \
  -H "Content-Type: application/json" \
  -X POST \
  -d '{
    "direction": "ingress",
    "protocol": "tcp",
    "port_range_min": 22,
    "port_range_max": 22,
    "ethertype": "IPv4",
    "remote_ip_prefix": "0.0.0.0/0"
  }'
```

The endpoint path is `/core/virtual-machines/{vm_id}/sg-rules` — NOT `/firewall-rules` or `/add-firewall-rule`.

## Polling for readiness (+ firewall in one loop)

The VM goes through statuses: `CREATING` → `BUILD` → `ACTIVE`. The `floating_ip` field populates when the VM is active. **Add the SSH firewall rule in the same loop** once the VM reaches ACTIVE — this avoids a second polling cycle:

```bash
for i in $(seq 1 30); do
  result=$(curl -s "$BASE/core/virtual-machines/$VM_ID" -H "api_key: $KEY")
  status=$(echo "$result" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('instance',d).get('status','UNKNOWN'))")
  ip=$(echo "$result" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('instance',d).get('floating_ip','none'))")
  echo "[$i] status=$status ip=$ip"
  if [ "$status" = "ACTIVE" ] && [ "$ip" != "none" ] && [ "$ip" != "null" ]; then
    echo "READY: $ip"
    # Add SSH firewall rule now that VM is ACTIVE
    curl -s "$BASE/core/virtual-machines/$VM_ID/sg-rules" \
      -H "api_key: $KEY" \
      -H "Content-Type: application/json" \
      -X POST \
      -d '{"direction":"ingress","protocol":"tcp","port_range_min":22,"port_range_max":22,"ethertype":"IPv4","remote_ip_prefix":"0.0.0.0/0"}'
    break
  fi
  sleep 10
done
```

Once active, the VM's keypair name and floating IP are in the `instance` object.

## VM details (post-creation)

```bash
curl -s "$BASE/core/virtual-machines/$VM_ID" -H "api_key: $KEY" | python3 -m json.tool
```

Key fields: `instance.floating_ip`, `instance.status`, `instance.power_state`, `instance.flavor.name`, `instance.image.name`.

## Connecting

After adding the SSH firewall rule, SSH is usually ready within 5-10 seconds:

```bash
ssh -i ~/.ssh/hyperstack-<name> -o StrictHostKeyChecking=no ubuntu@<floating_ip>
```

Default user is `ubuntu` for Ubuntu images. Add to `~/.ssh/config` for convenience:

```
Host aic-sim
    HostName <floating_ip>
    User ubuntu
    IdentityFile ~/.ssh/hyperstack-<name>
```

## Post-provisioning: install dependencies

Ubuntu 24.04 images enforce PEP 668 — bare `pip install` is blocked. Use `--break-system-packages` (disposable VMs only) or a venv:

```bash
# For disposable spot instances:
ssh ubuntu@<ip> "pip install --break-system-packages <packages>"

# For long-lived VMs, use a venv instead:
ssh ubuntu@<ip> "python3 -m venv ~/venv && source ~/venv/bin/activate && pip install <packages>"
```

For JAX with CUDA on an A100:
```bash
pip install --break-system-packages 'jax[cuda12]' flax optax numpy scipy matplotlib
```

## Running long jobs: avoid SSH output buffering

When running long scripts via SSH through a background process manager, stdout may not appear for minutes due to SSH-level buffering. Use `nohup` redirection to a log file instead:

```bash
# WRONG — output may be buffered for minutes:
ssh ubuntu@<ip> "python3 -u long_script.py"

# RIGHT — output lands in log immediately:
ssh ubuntu@<ip> "nohup python3 -u long_script.py > ~/run.log 2>&1 &"
# Then check progress with:
ssh ubuntu@<ip> "tail -20 ~/run.log"
```

## GPU flavor region availability

Not all GPU flavors are available in all regions. Key examples:
- **A100** — CANADA-1 only (spot and on-demand)
- **RTX A4000** — NORWAY-1 and CANADA-1
- **L40** — CANADA-1 only
- **H100** — CANADA-1 and US-1 (check stock)
- **RTX A6000** — CANADA-1 only

**Spot instances** have `ephemeral` local storage (e.g., 750GB on A100x1-spot), `local_storage_only: true`, and `no_snapshot: true`. Use them for ephemeral workloads — data on the root disk is lost on termination. For persistent data, upload to external storage before deleting the VM.

Check flavor availability before creating a VM:
```bash
curl -s "$BASE/core/flavors" -H "api_key: $KEY" | \
  python3 -c "
import json, sys
data = json.loads(sys.stdin.buffer.read())
for env in data.get('data', []):
    region = env['region_name']
    for f in env.get('flavors', []):
        gpu = f.get('gpu', '')
        if gpu:
            stock = 'YES' if f.get('stock_available') else 'NO'
            print(f'{region} | {f[\"name\"]} | GPU={gpu}x{f[\"gpu_count\"]} | RAM={f[\"ram\"]}GB | vCPUs={f[\"cpu\"]} | stock={stock}')
"
```

## SDK source as fallback

The HyperStack docs site is Docusaurus (JS-rendered) and often returns empty pages to curl/browser tools. When the docs are opaque, install the Python SDK and read the source:

```bash
pip install --break-system-packages git+https://github.com/NexGenCloud/hyperstack-sdk-python.git
```

The SDK models (in `hyperstack/models/`) document every field and its type. The API client (in `hyperstack/api/`) reveals endpoint paths via `resource_path` lines. Importing the SDK itself may fail due to pydantic version conflicts — but the source is readable as plain text and is the authoritative reference for payload schemas.

Key locations:
- `hyperstack/models/create_instances_payload.py` — VM creation fields
- `hyperstack/models/create_security_rule_payload.py` — firewall rule fields
- `hyperstack/api/virtual_machine_api.py` — all VM endpoints (grep for `resource_path`)

## VM deletion

Permanently delete a VM (stops billing immediately):

```bash
curl -s "$BASE/core/virtual-machines/$VM_ID" \
  -H "api_key: $KEY" \
  -X DELETE
```

The call returns `{"status": true, "message": "Instance is being deleted."}`.
Subsequent GET calls return 404 `"VM <id> does not exist"` within seconds.
The floating IP is released automatically.

After deletion, clean up:
```bash
# Remove local SSH key
rm -f ~/.ssh/hyperstack-<name> ~/.ssh/hyperstack-<name>.pub
```

Keypair deletion via the API (`DELETE /core/keypairs/{id}`) returns 404 — the endpoint path for keypair deletion differs from the SDK's `resource_path` line. Keypairs left behind are harmless (they only grant access to deleted VMs).
