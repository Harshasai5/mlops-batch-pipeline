# MLOps Batch Pipeline Task

## 📌 Overview

This project implements a simple MLOps-style batch pipeline that processes financial time-series data and generates trading signals using a rolling mean.

The pipeline includes:

* Config-based reproducibility
* Logging for observability
* Metrics output
* Docker support

---

## ⚙️ Workflow

1. Load configuration (`config.yaml`)
2. Load dataset (`data.csv`)
3. Validate data
4. Compute rolling mean
5. Generate signals
6. Compute metrics
7. Save output (`metrics.json`)
8. Log execution (`run.log`)

---

## 🧪 Run Locally

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the pipeline

```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

### Output

* `metrics.json` → metrics result
* `run.log` → execution logs

---

## 🐳 Run with Docker

### Build image

```bash
docker build -t mlops-task .
```

### Run container

```bash
docker run --rm -v $(pwd):/app mlops-task
```

> If this command doesn’t work on your system, replace `$(pwd)` with your project folder path.

---

## 📊 Example Output

### Success

```json
{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.4989,
    "latency_ms": 54,
    "seed": 42,
    "status": "success"
}
```

### Error

```json
{
    "version": "v1",
    "rows_processed": 0,
    "metric": "signal_rate",
    "value": null,
    "latency_ms": 35,
    "seed": null,
    "status": "error",
    "error_message": "Window must be a positive integer"
}
```

---

## 📁 Project Structure

```
Primetrade-R0/
│
├── run.py
├── config.yaml
├── data.csv
├── requirements.txt
├── Dockerfile
├── README.md
├── metrics.json
├── run.log
```

---

## ✅ Notes

* The pipeline generates `metrics.json` in both success and error cases.
* Designed to simulate a real-world MLOps batch pipeline.

---
