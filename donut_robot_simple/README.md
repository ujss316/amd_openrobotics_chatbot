# 🍩 ドーナツロボット（シンプル版）

## ファイル構成

```
donut_robot_simple/
├── chatbot/
│   └── app.py                  # Streamlitチャットボット
├── robot_control/
│   └── state_controller.py     # LeRobotコマンド実行
├── docker-compose.yml          # Docker起動設定
└── README.md
```

## 動作フロー

```
1. ユーザーがチャットボットに入力
   例: "チョコレートドーナツ3個ください"
   ↓
2. ZeroMQでstate_controllerに送信
   ↓
3. [モデル①] ドーナツ箱詰めコマンド実行
   - --dataset.single_task="チョコレートドーナツ3個ください"
   - チョコレート/ストロベリーの種類も指示に含まれる
   ↓
4. [トリガー] ロボがRボタンを押すまで待機
   - GPIO.wait_for_edge() でボタン検知
   ↓
5. [モデル②] 箱を閉めるコマンド実行
   - Rボタンが押されたら即座に実行
   ↓
6. タスク完了
```

## 起動方法

### Docker起動

```bash
docker-compose up
```

ブラウザで http://localhost:8501 にアクセス

### 手動起動

```bash
# ターミナル1: State Controller
cd robot_control
python state_controller.py

# ターミナル2: Chatbot
cd chatbot
streamlit run app.py
```

## 入力例

チャットボットに以下のように入力:

- **"チョコレートドーナツ3個ください"**
- **"ストロベリードーナツ2個ください"**
- **"チョコレート2個とストロベリー1個ください"**

→ この指示文がそのままモデル①の `--dataset.single_task` に代入されます

## パラメータ設定

### モデル①: ドーナツ箱詰め

`state_controller.py` の `MODEL_1_PARAMS` を編集:

```python
MODEL_1_PARAMS = {
    "robot_type": "so101_follower",
    "robot_port": "/dev/tty.usbmodem5A4B0468471",  # ← 実際のポート
    "robot_cameras": "{}",
    "robot_id": "main_follower",
    "dataset_repo_id": "repo_id",  # ← あなたのHF repo
    "dataset_num_episodes": "25",
    "dataset_episode_time_s": "30",
    "dataset_reset_time_s": "5",
    "dataset_fps": "30",
    "dataset_push_to_hub": "true",
    "policy_path": "yuto-urushima/smolvla-donut-packing",  # ← モデルパス
    "policy_device": "mps",  # cuda | mps | cpu
    "display_data": "true"
}
```

### モデル②: 箱を閉める

```python
MODEL_2_PARAMS = {
    "robot_type": "so101_follower",
    "robot_port": "/dev/tty.usbmodem5A4B0468471",  # ← 実際のポート
    "robot_cameras": "{}",
    "robot_id": "main_follower",
    "dataset_repo_id": "repo_id",
    "dataset_single_task": "Close the donut box lid",  # 固定指示
    "dataset_num_episodes": "25",
    "dataset_episode_time_s": "30",
    "dataset_reset_time_s": "5",
    "dataset_fps": "30",
    "dataset_push_to_hub": "true",
    "policy_path": "yuto-urushima/smolvla-box-closing",  # ← モデルパス
    "policy_device": "mps",
    "display_data": "true"
}
```

## Rボタン実装

### オプション1: GPIO（実機）

`state_controller.py` の該当部分を以下に置き換え:

```python
import RPi.GPIO as GPIO

R_BUTTON_PIN = 17  # 実際のピン番号

# Rボタン待機部分
print("\n[トリガー] Rボタン待機中...")
GPIO.setmode(GPIO.BCM)
GPIO.setup(R_BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.wait_for_edge(R_BUTTON_PIN, GPIO.RISING)
print("✓ Rボタン押下検知!")
```

### オプション2: シンプル待機（テスト用）

現在の実装（デフォルト）:

```python
time.sleep(5)  # 5秒待機
```

## 実行されるコマンド例

### モデル①（チャットボットの指示を使用）

```bash
python -m lerobot.record \
  --robot.type=so101_follower \
  --robot.port=/dev/tty.usbmodem5A4B0468471 \
  --robot.cameras={} \
  --robot.id=main_follower \
  --dataset.repo_id=repo_id \
  --dataset.single_task="チョコレートドーナツ3個ください" \
  --dataset.num_episodes=25 \
  --dataset.episode_time_s=30 \
  --dataset.reset_time_s=5 \
  --dataset.fps=30 \
  --dataset.push_to_hub=true \
  --policy.path=yuto-urushima/smolvla-donut-packing \
  --policy.device=mps \
  --display_data=true
```

### モデル②（固定指示）

```bash
python -m lerobot.record \
  --robot.type=so101_follower \
  --robot.port=/dev/tty.usbmodem5A4B0468471 \
  --robot.cameras={} \
  --robot.id=main_follower \
  --dataset.repo_id=repo_id \
  --dataset.single_task="Close the donut box lid" \
  --dataset.num_episodes=25 \
  --dataset.episode_time_s=30 \
  --dataset.reset_time_s=5 \
  --dataset.fps=30 \
  --dataset.push_to_hub=true \
  --policy.path=yuto-urushima/smolvla-box-closing \
  --policy.device=mps \
  --display_data=true
```

## トラブルシューティング

### デバイスが見つからない

```bash
# ポート確認（Mac）
ls /dev/tty.usbmodem*

# ポート確認（Linux）
ls /dev/ttyACM*

# 権限付与
sudo chmod 666 /dev/tty.usbmodem5A4B0468471
```

### ZeroMQが繋がらない

```bash
# ポート確認
netstat -an | grep 5555

# プロセス確認
ps aux | grep state_controller
ps aux | grep streamlit
```

### GPIOエラー

```bash
# RPi.GPIO インストール（Raspberry Pi）
pip install RPi.GPIO

# macOSの場合はGPIO使用不可（シミュレーション用にtime.sleepを使用）
```

## カスタマイズのポイント

### 1. ドーナツの種類判定

現在は指示文全体をモデルに渡していますが、種類を抽出したい場合:

```python
order_text = msg["order"]

# 種類抽出（例）
if "チョコレート" in order_text:
    donut_type = "chocolate"
elif "ストロベリー" in order_text:
    donut_type = "strawberry"

# モデル①に渡す指示文をカスタマイズ
task = f"Pack {donut_type} donuts: {order_text}"
```

### 2. Rボタンの動作確認

GPIO動作確認スクリプト:

```python
import RPi.GPIO as GPIO
import time

BUTTON_PIN = 17

GPIO.setmode(GPIO.BCM)
GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

print("Rボタンを押してください...")
GPIO.wait_for_edge(BUTTON_PIN, GPIO.RISING)
print("ボタンが押されました!")

GPIO.cleanup()
```

### 3. 双腕対応

モデル②で双腕を使う場合、`robot_port` に複数ポートを指定:

```python
"robot_port": "/dev/tty.usbmodem5A4B0468471,/dev/tty.usbmodem5A4B0468472"
```

---

**シンプル = 強い 🚀🍩**
