import zmq
import subprocess
import time

# =============================================================================
# 設定
# =============================================================================

# モデル①: ドーナツ箱詰め
MODEL_1_PARAMS = {
    "robot_type": "so101_follower",
    "robot_port": "/dev/tty.usbmodem5A4B0468471",
    "robot_cameras": "{}",
    "robot_id": "main_follower",
    "dataset_repo_id": "repo_id",
    "dataset_num_episodes": "25",
    "dataset_episode_time_s": "30",
    "dataset_reset_time_s": "5",
    "dataset_fps": "30",
    "dataset_push_to_hub": "true",
    "policy_path": "yuto-urushima/smolvla-donut-packing",
    "policy_device": "mps",
    "display_data": "true"
}

# モデル②: 箱を閉める
MODEL_2_PARAMS = {
    "robot_type": "so101_follower",
    "robot_port": "/dev/tty.usbmodem5A4B0468471",
    "robot_cameras": "{}",
    "robot_id": "main_follower",
    "dataset_repo_id": "repo_id",
    "dataset_single_task": "Close the donut box lid",
    "dataset_num_episodes": "25",
    "dataset_episode_time_s": "30",
    "dataset_reset_time_s": "5",
    "dataset_fps": "30",
    "dataset_push_to_hub": "true",
    "policy_path": "yuto-urushima/smolvla-box-closing",
    "policy_device": "mps",
    "display_data": "true"
}

# Rボタンピン設定（GPIO使用時）
R_BUTTON_PIN = 17  # 実際のピン番号に変更

# =============================================================================
# ZeroMQ受信設定
# =============================================================================

context = zmq.Context()
socket = context.socket(zmq.PULL)
socket.bind("tcp://*:5555")

print("="*60)
print("State Controller起動")
print("注文待機中...")
print("="*60)

# =============================================================================
# メインループ
# =============================================================================

while True:
    # チャットボットからメッセージ受信
    msg = socket.recv_json()
    order_text = msg["order"]
    
    print(f"\n{'='*60}")
    print(f"注文受信: {order_text}")
    print(f"{'='*60}")
    
    # ===================================================================
    # モデル①: ドーナツ箱詰め
    # ===================================================================
    print("\n[モデル①] ドーナツ箱詰め実行中...")
    print(f"プロンプト: {order_text}")
    
    cmd1 = [
        "python", "-m", "lerobot.record",
        f"--robot.type={MODEL_1_PARAMS['robot_type']}",
        f"--robot.port={MODEL_1_PARAMS['robot_port']}",
        f"--robot.cameras={MODEL_1_PARAMS['robot_cameras']}",
        f"--robot.id={MODEL_1_PARAMS['robot_id']}",
        f"--dataset.repo_id={MODEL_1_PARAMS['dataset_repo_id']}",
        f"--dataset.single_task={order_text}",  # ← チャットボットの指示文を代入
        f"--dataset.num_episodes={MODEL_1_PARAMS['dataset_num_episodes']}",
        f"--dataset.episode_time_s={MODEL_1_PARAMS['dataset_episode_time_s']}",
        f"--dataset.reset_time_s={MODEL_1_PARAMS['dataset_reset_time_s']}",
        f"--dataset.fps={MODEL_1_PARAMS['dataset_fps']}",
        f"--dataset.push_to_hub={MODEL_1_PARAMS['dataset_push_to_hub']}",
        f"--policy.path={MODEL_1_PARAMS['policy_path']}",
        f"--policy.device={MODEL_1_PARAMS['policy_device']}",
        f"--display_data={MODEL_1_PARAMS['display_data']}"
    ]
    
    print("\n実行コマンド:")
    print(" \\\n  ".join(cmd1))
    
    # コマンド実行
    result1 = subprocess.run(cmd1, capture_output=True, text=True)
    
    if result1.returncode == 0:
        print("✓ モデル①完了")
    else:
        print(f"✗ モデル①エラー:")
        print(result1.stderr)
        continue
    
    # ===================================================================
    # Rボタン待機（トリガー）
    # ===================================================================
    print("\n[トリガー] Rボタン待機中...")
    print("ロボがRボタンを押すのを待っています...")
    
    # オプション1: GPIO使用（実機）
    # import RPi.GPIO as GPIO
    # GPIO.setmode(GPIO.BCM)
    # GPIO.setup(R_BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    # GPIO.wait_for_edge(R_BUTTON_PIN, GPIO.RISING)
    
    # オプション2: シンプル待機（テスト用）
    time.sleep(5)  # 5秒待機（実際はGPIOに置き換え）
    
    print("✓ Rボタン押下検知!")
    
    # ===================================================================
    # モデル②: 箱を閉める
    # ===================================================================
    print("\n[モデル②] 箱を閉める実行中...")
    
    cmd2 = [
        "python", "-m", "lerobot.record",
        f"--robot.type={MODEL_2_PARAMS['robot_type']}",
        f"--robot.port={MODEL_2_PARAMS['robot_port']}",
        f"--robot.cameras={MODEL_2_PARAMS['robot_cameras']}",
        f"--robot.id={MODEL_2_PARAMS['robot_id']}",
        f"--dataset.repo_id={MODEL_2_PARAMS['dataset_repo_id']}",
        f"--dataset.single_task={MODEL_2_PARAMS['dataset_single_task']}",
        f"--dataset.num_episodes={MODEL_2_PARAMS['dataset_num_episodes']}",
        f"--dataset.episode_time_s={MODEL_2_PARAMS['dataset_episode_time_s']}",
        f"--dataset.reset_time_s={MODEL_2_PARAMS['dataset_reset_time_s']}",
        f"--dataset.fps={MODEL_2_PARAMS['dataset_fps']}",
        f"--dataset.push_to_hub={MODEL_2_PARAMS['dataset_push_to_hub']}",
        f"--policy.path={MODEL_2_PARAMS['policy_path']}",
        f"--policy.device={MODEL_2_PARAMS['policy_device']}",
        f"--display_data={MODEL_2_PARAMS['display_data']}"
    ]
    
    print("\n実行コマンド:")
    print(" \\\n  ".join(cmd2))
    
    # コマンド実行
    result2 = subprocess.run(cmd2, capture_output=True, text=True)
    
    if result2.returncode == 0:
        print("✓ モデル②完了")
    else:
        print(f"✗ モデル②エラー:")
        print(result2.stderr)
        continue
    
    print(f"\n{'='*60}")
    print("===== タスク完了 =====")
    print(f"{'='*60}\n")
