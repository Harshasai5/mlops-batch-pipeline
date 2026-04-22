import argparse
import pandas as pd
import yaml
import logging
import time
import json
import numpy as np
import sys
import os


# ---------------- CLI ----------------
def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True)
    parser.add_argument('--config', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--log-file', required=True)
    return parser.parse_args()


# ---------------- LOGGING ----------------
def setup_logging(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )


# ---------------- CONFIG ----------------
def load_config(config_path):
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        return config
    except Exception as e:
        raise Exception(f"Error loading config: {e}")


def validate_config(config):
    required_keys = ['seed', 'window', 'version']
    
    for key in required_keys:
        if key not in config:
            raise Exception(f"Missing config key: {key}")
    
    if not isinstance(config['window'], int) or config['window'] <= 0:
        raise Exception("Window must be a positive integer")


# ---------------- DATA ----------------
def load_data(input_path):
    try:
        df = pd.read_csv(input_path, header=None)
        df[0] = df[0].str.replace('"', '')
        df = df[0].str.split(',', expand=True)
        df.columns = df.iloc[0]
        df = df[1:].reset_index(drop=True)
        df.columns = df.columns.str.strip().str.lower()
        df['close'] = pd.to_numeric(df['close'], errors='coerce')
        return df
    except Exception as e:
        raise Exception(f"Error loading data: {e}")


def validate_data(df):
    if 'close' not in df.columns:
        raise Exception("Missing 'close' column in data")
    
    if df['close'].isnull().all():
        raise Exception("'close' column is empty or invalid")


# ---------------- LOGIC ----------------
def compute_signals(df, window):
    df['rolling_mean'] = df['close'].rolling(window=window).mean()
    df['signal'] = np.where(df['close'] > df['rolling_mean'], 1, 0)
    return df


def compute_metrics(df, config, start_time):
    rows_processed = len(df)
    signal_rate = df['signal'].mean()
    latency_ms = int((time.time() - start_time) * 1000)

    return {
        "version": config['version'],
        "rows_processed": rows_processed,
        "metric": "signal_rate",
        "value": float(signal_rate),
        "latency_ms": latency_ms,
        "seed": config['seed'],
        "status": "success"
    }


# ---------------- MAIN ----------------
def main():
    start_time = time.time()
    args = parse_args()

    # 🔥 Fix Windows path issue (IMPORTANT for Docker)
    args.output = os.path.basename(args.output)
    args.log_file = os.path.basename(args.log_file)

    setup_logging(args.log_file)
    logging.info("🚀 Starting pipeline")

    version = "v1"

    try:
        # CONFIG
        config = load_config(args.config)
        validate_config(config)
        np.random.seed(config['seed'])
        version = config.get("version", "v1")
        logging.info(f"⚙️ Config loaded: {config}")

        # DATA
        df = load_data(args.input)
        logging.info(f"📂 Data loaded with {len(df)} rows")

        validate_data(df)
        logging.info("🔍 Data validation successful")

        # LOGIC
        df = compute_signals(df, config['window'])
        logging.info("📊 Signals computed")

        # METRICS
        metrics = compute_metrics(df, config, start_time)
        logging.info(f"📈 Metrics computed: {metrics['value']:.4f}")

        # SAVE SUCCESS
        with open(args.output, 'w') as f:
            json.dump(metrics, f, indent=4)
        print(json.dumps(metrics))
        logging.info("💾 Metrics saved successfully")
        logging.info("✅ Pipeline completed")
        sys.exit(0)

    except Exception as e:
        logging.error(f"❌ Pipeline failed: {str(e)}")

        latency_ms = int((time.time() - start_time) * 1000)

        error_metrics = {
             "version": version,
             "status": "error",
            "error_message": str(e)
        }

        with open(args.output, 'w') as f:
            json.dump(error_metrics, f, indent=4)
        print(json.dumps(error_metrics))
        logging.info("❌ Error metrics saved")
        sys.exit(1)

if __name__ == "__main__":
    main()