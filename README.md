# pitchshield
## 1. Project Overview

This project implements an AI-driven Software-Defined Networking (SDN) framework for detecting and mitigating Distributed Denial-of-Service (DDoS) attacks in a smart football stadium network.

The framework integrates:

* Machine Learning for DDoS attack detection
* RYU SDN Controller
* OpenFlow
* Mininet
* CIC-DDoS2019 dataset
* Random Forest classifier
* Flask and Socket.IO dashboard
* Automated host blocking using SDN flow rules

The system monitors network traffic, extracts flow-level features, uses the trained ML model to identify suspicious traffic, and applies an OpenFlow blocking rule when an attack is detected.

---

## 2. System Architecture

The main components are:

```text
CIC-DDoS2019 Dataset
        |
        v
Machine Learning Model
        |
        v
Random Forest + Scaler
        |
        v
RYU SDN Controller
        |
        v
Mininet Smart Stadium Network
        |
        v
Traffic Monitoring
        |
        v
DDoS Detection
        |
        v
OpenFlow Blocking Rule
        |
        v
Flask Dashboard
```

---

## 3. Main Project Structure

```text
sdn-stadium-project/
│
├── controllers/
│   └── sdn_controller.py
│
├── dashboard/
│   ├── app.py
│   └── templates/
│       └── dashboard.html
│
├── topologies/
│   └── stadium_topo.py
│
├── ml_models/
│   ├── train_simple_model.py
│   ├── train_clean.py
│   ├── train_real_kagglehub.py
│   ├── download_kagglehub.py
│   └── trained/
│       ├── simple_model.pkl
│       └── simple_scaler.pkl
│
├── data/
│   ├── processed/
│   └── raw/
│
├── test_all_attacks.py
├── requirements.txt
└── README.md
```

---

## 4. Requirements

The recommended environment is Ubuntu Linux because the project uses Mininet, RYU, Open vSwitch, and Linux networking tools.

### Software

* Ubuntu Linux
* Python 3
* Mininet
* Open vSwitch
* RYU SDN Controller
* Git
* Python virtual environment
* Required Python packages

### Hardware

A computer with sufficient RAM and CPU resources to run Mininet, the SDN controller, the ML model, and the dashboard simultaneously is recommended.

---

## 5. Clone the Repository

Clone the project:

```bash
git clone <YOUR-GITHUB-REPOSITORY-URL>
```

Move into the project directory:

```bash
cd sdn-stadium-project
```

---

## 6. Create a Python Virtual Environment

Create a new virtual environment:

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

Upgrade pip:

```bash
pip install --upgrade pip
```

---

## 7. Install Python Dependencies

Install the required packages:

```bash
pip install -r requirements.txt
```

### RYU

RYU is required for the SDN controller.

If RYU is not already installed in the environment, install the project-compatible RYU package separately:

```bash
pip install ryu
```

Verify:

```bash
ryu-manager --version
```

---

## 8. Verify Mininet

Check whether Mininet is installed:

```bash
sudo mn --version
```

Open vSwitch should also be available.

Check:

```bash
sudo systemctl status openvswitch-switch
```

If Mininet or Open vSwitch is not installed, install them using the appropriate Ubuntu packages before continuing.

---

## 9. Verify the Trained Model

The SDN controller loads the following files:

```text
ml_models/trained/simple_model.pkl
ml_models/trained/simple_scaler.pkl
```

Make sure both files exist:

```bash
ls -lh ml_models/trained/
```

You should see:

```text
simple_model.pkl
simple_scaler.pkl
```

These files are loaded automatically by:

```text
controllers/sdn_controller.py
```

---

# 10. Start the SDN Controller

Open **Terminal 1**.

Go to the project directory:

```bash
cd sdn-stadium-project
```

Activate the environment:

```bash
source venv/bin/activate
```

Start the RYU controller:

```bash
ryu-manager controllers/sdn_controller.py --verbose
```

The controller should display messages indicating that the SDN controller has started.

Keep this terminal running.

---

# 11. Start the Dashboard

Open **Terminal 2**.

Go to the project directory:

```bash
cd sdn-stadium-project
```

Activate the environment:

```bash
source venv/bin/activate
```

Start the Flask dashboard:

```bash
python3 dashboard/app.py
```

The dashboard runs on:

```text
http://localhost:5000
```

Open a web browser and visit:

```text
http://localhost:5000
```

Keep this terminal running.

---

# 12. Start the Mininet Stadium Topology

Open **Terminal 3**.

First clean any previous Mininet configuration:

```bash
sudo mn -c
```

Then start the stadium topology:

```bash
sudo mn --custom topologies/stadium_topo.py --topo stadium --controller remote --mac --switch ovsk
```

The topology contains:

* 20 stadium/fan hosts
* 4 logical stadium zones
* 3 servers
* 2 attacker hosts
* 1 core OpenFlow switch

The remote controller connects to the RYU controller running in Terminal 1.

---

# 13. Verify the Mininet Network

Inside the Mininet CLI, run:

```text
nodes
```

You should see the stadium hosts, servers, and attackers.

Check the links:

```text
net
```

Check connectivity:

```text
pingall
```

Display the available hosts:

```text
dump
```

---

# 14. Test the SDN Controller

From the Mininet CLI, test connectivity between hosts.

For example:

```text
n1 ping -c 4 video
```

You can also test:

```text
n1 ping -c 4 web
```

The controller should receive packet-in events and maintain traffic statistics.

---

# 15. ML-Based DDoS Detection

The controller periodically extracts traffic features for active sources.

The current controller uses the following features:

```text
Flow Duration
Total Forward Packets
Total Backward Packets
Flow Bytes/s
Flow Packets/s
```

The features are scaled using the trained scaler and passed to the Random Forest model.

The controller checks traffic after packet-count intervals and generates an attack alert when the model classifies the traffic as malicious.

---

# 16. DDoS Mitigation

When an attack is detected, the controller:

1. Identifies the source host.
2. Records the attack.
3. Adds the source host to the blocked-host list.
4. Installs an OpenFlow rule matching the source MAC address.
5. Drops packets from the malicious source.
6. Keeps the host blocked for the configured blocking duration.

The current controller configuration uses a blocking duration of:

```text
60 seconds
```

---

# 17. Dashboard

The Flask dashboard can be accessed at:

```text
http://localhost:5000
```

The dashboard provides monitoring information such as:

* Packet rate
* Active attacks
* Blocked hosts
* CPU usage
* Memory usage
* Attack history

---

# 18. Machine Learning Model

The project contains trained model files in:

```text
ml_models/trained/
```

The training script is:

```text
ml_models/train_simple_model.py
```

To train the model again, first make sure the required processed dataset exists.

Then run:

```bash
python3 ml_models/train_simple_model.py
```

The trained model and scaler are saved as:

```text
ml_models/trained/simple_model.pkl
ml_models/trained/simple_scaler.pkl
```

---

# 19. Dataset

The project uses data derived from the CIC-DDoS2019 dataset.

The project contains dataset files under:

```text
data/raw/
```

and processed data under:

```text
data/processed/
```

Large raw datasets should not be unnecessarily duplicated in the Git repository.

For reproducibility, researchers should follow the dataset preparation procedure documented by the project authors.

---

# 20. Attack Testing

The project contains:

```text
test_all_attacks.py
```

This script is intended to test multiple DDoS attack categories.

Before using the script, make sure the corresponding attack scripts and test environment are present.

The current test script references attack files under:

```text
attacks/
```

Therefore, the attack-testing section should only be used after the required attack scripts have been added to the repository and verified.

---

# 21. Stopping the Experiment

Stop the Mininet network:

```text
exit
```

Then clean Mininet:

```bash
sudo mn -c
```

Stop the RYU controller with:

```text
Ctrl+C
```

Stop the Flask dashboard with:

```text
Ctrl+C
```

---

# 22. Reproducibility

For a complete reproducibility test, perform the following sequence:

```text
1. Clone the repository
2. Create the Python environment
3. Install dependencies
4. Verify the trained model
5. Start RYU controller
6. Start Flask dashboard
7. Start Mininet topology
8. Verify network connectivity
9. Generate test traffic
10. Observe controller detection
11. Verify mitigation/blocking
12. Observe dashboard output
```

All commands and paths should be tested on a clean Ubuntu environment before using this repository as the official supplementary implementation for an academic publication.

---

## 23. Important Notes

The repository should not contain:

```text
venv/
__pycache__/
*.pyc
.env
passwords
API keys
private credentials
```

The Python virtual environment should be recreated by each researcher using:

```bash
python3 -m venv venv
```

and:

```bash
pip install -r requirements.txt
```


## 24. Research Purpose

This repository is provided to support the implementation, experimentation, and reproducibility of the proposed AI-driven SDN framework for DDoS detection and mitigation in smart football stadium networks.
