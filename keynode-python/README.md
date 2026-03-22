# KeyNode Python SDK & CLI

Official Python SDK and CLI for KeyNode.

## Installation

### From source

```bash
git clone <YOUR_REPO_URL>
cd keynode-python
pip install .

Development install
pip install -e .
Authentication

You need a KeyNode API key.

CLI login
keynode auth login
Environment variables
export KEYNODE_API_KEY="kn_xxx"
export KEYNODE_BASE_URL="https://api.keynode.es"
CLI Usage
Runs

List runs:

keynode run list

Get a run:

keynode run get 365

Show manifest:

keynode run manifest 365

Download manifest:

keynode run download-manifest 365

List artifacts:

keynode run artifacts 365

Download artifacts tarball:

keynode run download-artifacts 365

Create run from JSON payload:

keynode run create -f payload.json

Cancel a run:

keynode run cancel 365

Retry a run immediately:

keynode run retry 365

Clone retry:

keynode run clone-retry 365

Resume run:

keynode run resume 365
Datasets

List datasets:

keynode dataset list

Upload a dataset:

keynode dataset upload ./train.csv --name my-train

Download a dataset:

keynode dataset download 17

Delete a dataset:

keynode dataset delete 17
Sources

List sources:

keynode source list

Upload a source archive:

keynode source upload ./my_code.tar.gz

Delete a source:

keynode source delete 4
Secrets

List secrets:

keynode secret list

Create a secret:

keynode secret create --name HF_TOKEN

Delete a secret:

keynode secret delete 2
Python SDK Usage
from keynode import KeyNodeClient

with KeyNodeClient(
    base_url="https://api.keynode.es",
    api_key="kn_xxx",
) as client:
    runs = client.runs.list()
    print(runs)
Create a run
from keynode import KeyNodeClient

payload = {
    "name": "sdk-test-run",
    "image": "registry.keynode.es/keynode-jupyter-scipy-ssh:v1",
    "cmd": "python -c \"print('hello from sdk')\"",
    "cpus": 2,
    "memory_gb": 4,
    "gpu_count": 1,
}

with KeyNodeClient(
    base_url="https://api.keynode.es",
    api_key="kn_xxx",
) as client:
    result = client.runs.create(payload)
    print(result)
Work with datasets
from keynode import KeyNodeClient

with KeyNodeClient(
    base_url="https://api.keynode.es",
    api_key="kn_xxx",
) as client:
    datasets = client.datasets.list()
    print(datasets)
Package structure

keynode → Python SDK

keynode_cli → CLI app