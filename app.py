from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from datetime import datetime, timedelta
from collections import deque
import random

app = Flask(__name__)
app.secret_key = "secret_key_2025"

# ---- In-memory data stores ----
LOGS = deque(maxlen=200)
PRICE_HISTORY = deque(maxlen=100)
RSI_HISTORY = deque(maxlen=100)
MACD_HISTORY = deque(maxlen=100)
VOLATILITY_HISTORY = deque(maxlen=100)

now = datetime.now()
for i in range(60):
    price = round(40000 + random.uniform(-250, 250), 2)
    PRICE_HISTORY.append({"time": (now - timedelta(seconds=(60-i)*30)).isoformat(), "price": price})
    RSI_HISTORY.append({"time": (now - timedelta(seconds=(60-i)*30)).isoformat(), "rsi": random.uniform(30, 70)})
    MACD_HISTORY.append({"time": (now - timedelta(seconds=(60-i)*30)).isoformat(), "macd": random.uniform(-5, 5)})
    VOLATILITY_HISTORY.append({"time": (now - timedelta(seconds=(60-i)*30)).isoformat(), "vol": random.uniform(0, 3)})

# RL Bot Status
RLBOT = {
    "current_action": "HOLD",
    "last_5_actions": ["HOLD", "BUY", "SELL", "HOLD", "BUY"],
    "open_positions": 2,
    "confidence": 0.75,
    "pnl": 4.6,
    "total_trades": 127
}

# Dashboard contents
DASHBOARD_CONTENT = {
    "market_context": "BTC/USDT is showing moderate bullish recovery with support near 38,900 USD.",
    "cross_asset_analysis": "ETH/USDT and LTC/USDT show correlated bullish trends.",
    "recommendations": [
        "Hold current positions until trend confirmation.",
        "Limit exposure on high-volatility pairs.",
        "Diversify across multiple crypto pairs."
    ],
    "market_news": [
        "Bitcoin surges 3% after ETF approval.",
        "Ethereum sees increased adoption in DeFi.",
        "Regulatory uncertainty impacts altcoins.",
        "Global macro trends influence crypto markets.",
        "Large whale movements detected in BTC."
    ]
}

PIN = "123456"

# --- Helper ---
def add_log(level, msg):
    LOGS.appendleft({
        "ts": datetime.now().isoformat(),
        "lvl": level,
        "msg": msg
    })

def simulate_tick():
    """Simulate new prices and metrics"""
    last_price = PRICE_HISTORY[-1]["price"]
    new_price = last_price + random.uniform(-80, 80)
    PRICE_HISTORY.append({"time": datetime.now().isoformat(), "price": round(new_price, 2)})
    RSI_HISTORY.append({"time": datetime.now().isoformat(), "rsi": random.uniform(30, 70)})
    MACD_HISTORY.append({"time": datetime.now().isoformat(), "macd": random.uniform(-5, 5)})
    VOLATILITY_HISTORY.append({"time": datetime.now().isoformat(), "vol": random.uniform(0, 3)})

    # RL Bot
    action = random.choice(["BUY", "SELL", "HOLD"])
    RLBOT["current_action"] = action
    RLBOT["last_5_actions"].append(action)
    if len(RLBOT["last_5_actions"]) > 5:
        RLBOT["last_5_actions"].pop(0)
    RLBOT["open_positions"] = random.randint(0, 5)
    RLBOT["confidence"] = round(random.uniform(0.5, 1.0), 2)
    RLBOT["pnl"] = round(random.uniform(-5, 15), 2)
    RLBOT["total_trades"] += random.randint(0,2)

    add_log("INFO", f"Market tick updated: Price {round(new_price,2)} USD, RL Action {action}")

# ---- Routes ----
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("pin") == PIN:
            session["auth"] = True
            return redirect(url_for("dashboard"))
        else:
            return render_template("login.html", error="Incorrect PIN.")
    return render_template("login.html", error=None)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
def dashboard():
    if not session.get("auth"):
        return redirect(url_for("login"))
    return render_template("dashboard.html")

# ---- APIs ----
@app.route("/api/price")
def api_price():
    simulate_tick()
    return jsonify(list(PRICE_HISTORY)[-60:])

@app.route("/api/chart_analysis")
def api_chart_analysis():
    return jsonify({
        "rsi": list(RSI_HISTORY)[-60:],
        "macd": list(MACD_HISTORY)[-60:],
        "volatility": list(VOLATILITY_HISTORY)[-60:]
    })

@app.route("/api/rlbot")
def api_rlbot():
    return jsonify(RLBOT)

@app.route("/api/dashboard_contents")
def api_dashboard_contents():
    return jsonify(DASHBOARD_CONTENT)

@app.route("/api/logs")
def api_logs():
    return jsonify(list(LOGS)[:50])

if __name__ == "__main__":
    app.run(debug=True, port=5000)
