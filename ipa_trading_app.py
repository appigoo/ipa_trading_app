import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="IPA Trading System | 機構價格行為",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CSS Styling ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Noto+Sans+TC:wght@400;700;900&display=swap');

:root {
    --bg-primary: #0a0e1a;
    --bg-secondary: #111827;
    --bg-card: #1a2235;
    --accent-gold: #f5c518;
    --accent-green: #00d4aa;
    --accent-red: #ff4757;
    --accent-blue: #4dabf7;
    --text-primary: #e8eaf0;
    --text-muted: #6b7a99;
    --border: #1e2d4a;
}

html, body, [class*="css"] {
    font-family: 'Noto Sans TC', sans-serif;
    background-color: var(--bg-primary);
    color: var(--text-primary);
}

.stApp {
    background: linear-gradient(135deg, #0a0e1a 0%, #0d1526 50%, #0a0e1a 100%);
}

/* Header */
.main-header {
    background: linear-gradient(90deg, #0a0e1a, #1a2235, #0a0e1a);
    border-bottom: 2px solid var(--accent-gold);
    padding: 1.5rem 2rem;
    margin-bottom: 2rem;
    text-align: center;
}
.main-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 2rem;
    font-weight: 700;
    color: var(--accent-gold);
    letter-spacing: 4px;
    text-transform: uppercase;
    margin: 0;
}
.main-subtitle {
    color: var(--text-muted);
    font-size: 0.85rem;
    letter-spacing: 2px;
    margin-top: 0.3rem;
}

/* Cards */
.metric-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}
.metric-card h4 {
    color: var(--text-muted);
    font-size: 0.7rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin: 0 0 0.4rem 0;
    font-family: 'JetBrains Mono', monospace;
}
.metric-card .value {
    font-size: 1.6rem;
    font-weight: 700;
    font-family: 'JetBrains Mono', monospace;
}
.metric-card .value.green { color: var(--accent-green); }
.metric-card .value.red { color: var(--accent-red); }
.metric-card .value.gold { color: var(--accent-gold); }
.metric-card .value.blue { color: var(--accent-blue); }

/* Signal Cards */
.signal-card {
    border-radius: 10px;
    padding: 1.2rem;
    margin-bottom: 1rem;
    border-left: 4px solid;
    position: relative;
    overflow: hidden;
}
.signal-card.bullish {
    background: linear-gradient(135deg, #0d2818, #0a1f14);
    border-left-color: var(--accent-green);
}
.signal-card.bearish {
    background: linear-gradient(135deg, #2a0a0a, #1f0d0d);
    border-left-color: var(--accent-red);
}
.signal-card.neutral {
    background: linear-gradient(135deg, #1a1a2e, #16213e);
    border-left-color: var(--accent-blue);
}
.signal-title {
    font-family: 'JetBrains Mono', monospace;
    font-weight: 700;
    font-size: 0.95rem;
    letter-spacing: 1px;
    margin-bottom: 0.5rem;
}
.signal-badge {
    display: inline-block;
    padding: 0.2rem 0.7rem;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 1px;
    font-family: 'JetBrains Mono', monospace;
}
.badge-buy { background: rgba(0,212,170,0.2); color: var(--accent-green); border: 1px solid var(--accent-green); }
.badge-sell { background: rgba(255,71,87,0.2); color: var(--accent-red); border: 1px solid var(--accent-red); }
.badge-wait { background: rgba(77,171,247,0.2); color: var(--accent-blue); border: 1px solid var(--accent-blue); }

/* Pattern Guide */
.pattern-box {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1rem;
    margin-bottom: 0.8rem;
    cursor: pointer;
    transition: all 0.2s;
}
.pattern-box:hover {
    border-color: var(--accent-gold);
    transform: translateX(4px);
}
.pattern-name {
    font-family: 'JetBrains Mono', monospace;
    font-weight: 700;
    color: var(--accent-gold);
    font-size: 0.85rem;
}
.pattern-desc {
    color: var(--text-muted);
    font-size: 0.78rem;
    margin-top: 0.3rem;
    line-height: 1.5;
}

/* Zone labels */
.zone-supply {
    background: rgba(255,71,87,0.15);
    border: 1px solid var(--accent-red);
    border-radius: 4px;
    padding: 0.2rem 0.6rem;
    font-size: 0.75rem;
    color: var(--accent-red);
    font-family: 'JetBrains Mono', monospace;
}
.zone-demand {
    background: rgba(0,212,170,0.15);
    border: 1px solid var(--accent-green);
    border-radius: 4px;
    padding: 0.2rem 0.6rem;
    font-size: 0.75rem;
    color: var(--accent-green);
    font-family: 'JetBrains Mono', monospace;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: var(--bg-secondary);
    border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stTextInput label,
section[data-testid="stSidebar"] .stSlider label {
    color: var(--text-muted) !important;
    font-size: 0.8rem !important;
    letter-spacing: 1px !important;
    font-family: 'JetBrains Mono', monospace !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: var(--bg-secondary);
    border-radius: 8px;
    padding: 4px;
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: var(--text-muted);
    border-radius: 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
    letter-spacing: 1px;
}
.stTabs [aria-selected="true"] {
    background: var(--bg-card) !important;
    color: var(--accent-gold) !important;
}

/* Divider */
.section-header {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    letter-spacing: 3px;
    color: var(--text-muted);
    text-transform: uppercase;
    border-bottom: 1px solid var(--border);
    padding-bottom: 0.5rem;
    margin: 1.5rem 0 1rem 0;
}

/* Hide default elements */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1rem; }

/* Trade plan table */
.trade-table {
    width: 100%;
    border-collapse: collapse;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem;
}
.trade-table th {
    background: #1e2d4a;
    color: var(--accent-gold);
    padding: 0.6rem 1rem;
    text-align: left;
    letter-spacing: 1px;
    font-size: 0.72rem;
}
.trade-table td {
    padding: 0.6rem 1rem;
    border-bottom: 1px solid var(--border);
    color: var(--text-primary);
}
.trade-table tr:hover td { background: var(--bg-card); }

/* Scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }

/* AI Analysis */
.ai-summary-box {
    background: linear-gradient(135deg, #0d1f35, #111827);
    border: 1px solid #f5c518;
    border-radius: 12px;
    padding: 1.5rem 2rem;
    margin: 1.5rem 0;
    position: relative;
    overflow: hidden;
}
.ai-summary-box::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, #f5c518, transparent);
}
.ai-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background: rgba(245,197,24,0.15);
    border: 1px solid rgba(245,197,24,0.4);
    border-radius: 20px;
    padding: 0.3rem 0.9rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: #f5c518;
    letter-spacing: 1px;
    margin-bottom: 1rem;
}
.ai-verdict {
    font-size: 1.4rem;
    font-weight: 900;
    font-family: 'Noto Sans TC', sans-serif;
    margin: 0.5rem 0 1rem 0;
    line-height: 1.4;
}
.ai-section-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 2px;
    color: #f5c518;
    text-transform: uppercase;
    margin: 1.2rem 0 0.4rem 0;
}
.ai-text {
    color: #c8d3e8;
    font-size: 0.88rem;
    line-height: 1.8;
}
.ai-text strong { color: #e8eaf0; }
.ai-bullet {
    color: #a0aec0;
    font-size: 0.85rem;
    line-height: 2;
    padding-left: 0.5rem;
}
.verdict-buy { color: #00d4aa; }
.verdict-sell { color: #ff4757; }
.verdict-neutral { color: #f5c518; }
.pulse-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    background: #f5c518;
    display: inline-block;
    animation: pulse 1.5s infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.4; transform: scale(0.8); }
}
.ai-thinking {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    color: #6b7a99;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem;
    padding: 1rem;
}
.stTextArea textarea {
    background: #111827 !important;
    color: #e8eaf0 !important;
    border: 1px solid #1e2d4a !important;
    font-family: 'Noto Sans TC', sans-serif !important;
    font-size: 0.88rem !important;
}

</style>
""", unsafe_allow_html=True)

# ─── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <div class="main-title">⬡ IPA TRADING SYSTEM</div>
    <div class="main-subtitle">機構價格行為分析系統 · INSTITUTIONAL PRICE ACTION</div>
</div>
""", unsafe_allow_html=True)

# ─── Helper Functions ──────────────────────────────────────────────────────────

@st.cache_data(ttl=300)
def fetch_data(ticker, period, interval):
    try:
        df = yf.download(ticker, period=period, interval=interval, progress=False, auto_adjust=True)
        if df.empty:
            return None
        df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
        df.dropna(inplace=True)
        return df
    except Exception as e:
        st.error(f"資料下載失敗: {e}")
        return None


def calc_indicators(df):
    """Calculate all technical indicators needed for IPA patterns"""
    close = df['Close']
    high = df['High']
    low = df['Low']
    n = len(df)

    # EMAs
    df['EMA20'] = close.ewm(span=20, adjust=False).mean()
    df['EMA50'] = close.ewm(span=50, adjust=False).mean()
    df['EMA200'] = close.ewm(span=200, adjust=False).mean()

    # ATR (pure python)
    tr_list = []
    for i in range(1, n):
        tr = max(
            float(high.iloc[i]) - float(low.iloc[i]),
            abs(float(high.iloc[i]) - float(close.iloc[i-1])),
            abs(float(low.iloc[i]) - float(close.iloc[i-1]))
        )
        tr_list.append(tr)
    tr_series = pd.Series([tr_list[0]] + tr_list, index=df.index)
    df['ATR'] = tr_series.ewm(span=14, adjust=False).mean()

    # RSI
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(span=14, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(span=14, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    df['RSI'] = 100 - (100 / (1 + rs))

    # MACD
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    df['MACD'] = ema12 - ema26
    df['MACD_Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
    df['MACD_Hist'] = df['MACD'] - df['MACD_Signal']

    # Volume MA
    df['Vol_MA20'] = df['Volume'].rolling(20).mean()

    # Swing High/Low (for HH/LL/LH/HL detection)
    window = 5
    df['SwingHigh'] = df['High'][(df['High'] == df['High'].rolling(window*2+1, center=True).max())]
    df['SwingLow'] = df['Low'][(df['Low'] == df['Low'].rolling(window*2+1, center=True).min())]

    return df


def detect_supply_demand_zones(df, lookback=50):
    """Detect Supply and Demand zones"""
    zones = []
    recent = df.tail(lookback).copy()

    for i in range(2, len(recent)-2):
        h = float(recent['High'].iloc[i])
        l = float(recent['Low'].iloc[i])
        c = float(recent['Close'].iloc[i])
        o = float(recent['Open'].iloc[i])
        atr = float(recent['ATR'].iloc[i]) if not np.isnan(recent['ATR'].iloc[i]) else (h-l)

        # Supply Zone: Bearish candle with strong momentum down
        if o > c and (o - c) > 0.6 * (h - l) and (h - l) > atr * 0.8:
            next_close = float(recent['Close'].iloc[i+1])
            if next_close < l:  # Confirmation: next bar breaks below
                zones.append({
                    'type': 'supply',
                    'top': h,
                    'bottom': max(o, c),
                    'idx': recent.index[i],
                    'strength': min(3, int((h - l) / atr))
                })

        # Demand Zone: Bullish candle with strong momentum up
        if c > o and (c - o) > 0.6 * (h - l) and (h - l) > atr * 0.8:
            next_close = float(recent['Close'].iloc[i+1])
            if next_close > h:  # Confirmation
                zones.append({
                    'type': 'demand',
                    'top': min(o, c),
                    'bottom': l,
                    'idx': recent.index[i],
                    'strength': min(3, int((h - l) / atr))
                })

    return zones[-6:] if len(zones) > 6 else zones  # Return most recent zones


def detect_ipa_patterns(df):
    """Detect IPA patterns from the cheat sheet"""
    signals = []
    if len(df) < 30:
        return signals

    close = df['Close'].values
    high = df['High'].values
    low = df['Low'].values
    open_ = df['Open'].values
    atr = df['ATR'].values
    rsi = df['RSI'].values
    macd = df['MACD'].values
    macd_sig = df['MACD_Signal'].values

    n = len(df)
    cur = n - 1  # current bar index

    # ── 1. QM Quick Retest ─────────────────────────────
    try:
        # Look for HH -> LL -> bounce to QML (resistance) -> bearish
        if n > 20:
            # Find recent HH
            lookback = min(30, n-1)
            hh_idx = np.argmax(high[-lookback:-5]) + (n - lookback)
            ll_idx = np.argmin(low[hh_idx:cur-2]) + hh_idx

            if hh_idx < ll_idx < cur - 2:
                qml = high[hh_idx]  # QML = previous HH
                cur_close = float(close[cur])
                cur_high = float(high[cur])
                atr_val = float(atr[cur]) if not np.isnan(atr[cur]) else 1.0

                # Price bouncing up toward QML (within 1.5 ATR)
                if abs(cur_close - qml) < atr_val * 1.5 and cur_close < qml:
                    rsi_val = float(rsi[cur]) if not np.isnan(rsi[cur]) else 50
                    if rsi_val > 55:  # Overbought zone near resistance
                        signals.append({
                            'pattern': 'QM Quick Retest',
                            'pattern_zh': 'QM 快速回測',
                            'direction': 'SELL',
                            'strength': 'HIGH' if rsi_val > 65 else 'MEDIUM',
                            'entry': round(qml, 4),
                            'stop': round(qml + atr_val * 1.5, 4),
                            'target': round(float(low[ll_idx]), 4),
                            'description': f'價格回測QML阻力位 {qml:.4f}，RSI={rsi_val:.1f} 過熱，做空機會',
                            'action': '等待K線確認在QML收陰後入場做空',
                        })
    except:
        pass

    # ── 2. Fakeout V1 ──────────────────────────────────
    try:
        if n > 15:
            recent_high = float(max(high[-20:-2]))
            recent_low = float(min(low[-20:-2]))
            cur_high = float(high[cur])
            cur_low = float(low[cur])
            cur_close = float(close[cur])
            atr_val = float(atr[cur]) if not np.isnan(atr[cur]) else 1.0

            # Bearish Fakeout: Price spiked above recent high but closed back below
            if cur_high > recent_high and cur_close < recent_high - atr_val * 0.2:
                signals.append({
                    'pattern': 'Fakeout V1 (Bearish)',
                    'pattern_zh': '假突破 V1（做空）',
                    'direction': 'SELL',
                    'strength': 'HIGH',
                    'entry': round(cur_close, 4),
                    'stop': round(cur_high + atr_val * 0.5, 4),
                    'target': round(cur_close - (cur_high - cur_close) * 2, 4),
                    'description': f'價格假突破前高 {recent_high:.4f} 後收回，機構誘多陷阱',
                    'action': '在假突破K線收盤後立即入場做空，止損設在假突破高點上方',
                })

            # Bullish Fakeout: Price spiked below recent low but closed back above
            if cur_low < recent_low and cur_close > recent_low + atr_val * 0.2:
                signals.append({
                    'pattern': 'Fakeout V1 (Bullish)',
                    'pattern_zh': '假突破 V1（做多）',
                    'direction': 'BUY',
                    'strength': 'HIGH',
                    'entry': round(cur_close, 4),
                    'stop': round(cur_low - atr_val * 0.5, 4),
                    'target': round(cur_close + (cur_close - cur_low) * 2, 4),
                    'description': f'價格假突破前低 {recent_low:.4f} 後收回，機構誘空陷阱',
                    'action': '在假突破K線收盤後立即入場做多，止損設在假突破低點下方',
                })
    except:
        pass

    # ── 3. SR Flip (Fakeout V2) ────────────────────────
    try:
        if n > 25:
            atr_val = float(atr[cur]) if not np.isnan(atr[cur]) else 1.0
            # Find a previous resistance that was broken and now acting as support
            past_highs = high[-25:-5]
            past_lows = low[-25:-5]
            cur_close = float(close[cur])

            for ph in past_highs:
                if abs(cur_close - float(ph)) < atr_val * 0.5:
                    # Price is now resting on old resistance (SR Flip - bullish)
                    macd_val = float(macd[cur]) if not np.isnan(macd[cur]) else 0
                    macd_s = float(macd_sig[cur]) if not np.isnan(macd_sig[cur]) else 0
                    if macd_val > macd_s:
                        signals.append({
                            'pattern': 'SR Flip (Bullish)',
                            'pattern_zh': 'SR 翻轉（阻力變支撐）',
                            'direction': 'BUY',
                            'strength': 'MEDIUM',
                            'entry': round(cur_close, 4),
                            'stop': round(cur_close - atr_val * 1.2, 4),
                            'target': round(cur_close + atr_val * 2.5, 4),
                            'description': f'舊阻力位 {float(ph):.4f} 翻轉為支撐，MACD確認多頭動能',
                            'action': '在SR翻轉支撐位買入，MACD需在0軸上方或金叉',
                        })
                    break
    except:
        pass

    # ── 4. Compression / Squeeze ───────────────────────
    try:
        if n > 20:
            recent_ranges = [float(high[i]) - float(low[i]) for i in range(-15, -1)]
            avg_range = np.mean(recent_ranges)
            older_ranges = [float(high[i]) - float(low[i]) for i in range(-30, -15)]
            older_avg = np.mean(older_ranges) if older_ranges else avg_range
            atr_val = float(atr[cur]) if not np.isnan(atr[cur]) else 1.0

            # Compression: recent volatility significantly lower than before
            if avg_range < older_avg * 0.6 and avg_range < atr_val * 0.7:
                cur_close = float(close[cur])
                ema20 = float(df['EMA20'].iloc[cur]) if not np.isnan(df['EMA20'].iloc[cur]) else cur_close
                direction = 'BUY' if cur_close > ema20 else 'SELL'
                signals.append({
                    'pattern': 'Compression (CP)',
                    'pattern_zh': '壓縮形態（CP）',
                    'direction': direction,
                    'strength': 'MEDIUM',
                    'entry': round(cur_close, 4),
                    'stop': round(cur_close - atr_val * 1.5, 4) if direction == 'BUY' else round(cur_close + atr_val * 1.5, 4),
                    'target': round(cur_close + atr_val * 3.0, 4) if direction == 'BUY' else round(cur_close - atr_val * 3.0, 4),
                    'description': f'價格進入壓縮盤整，波幅收縮至ATR {avg_range:.4f}，蓄勢待發',
                    'action': f'等待突破壓縮區間方向確認後入場，預期爆發方向：{"向上" if direction == "BUY" else "向下"}',
                })
    except:
        pass

    # ── 5. 3 Drive ─────────────────────────────────────
    try:
        if n > 30:
            # Simplified 3 Drive: 3 consecutive higher highs (bearish) or lower lows (bullish)
            h1 = float(high[-10])
            h2 = float(high[-6])
            h3 = float(high[-2])
            l1 = float(low[-10])
            l2 = float(low[-6])
            l3 = float(low[-2])
            atr_val = float(atr[cur]) if not np.isnan(atr[cur]) else 1.0
            rsi_val = float(rsi[cur]) if not np.isnan(rsi[cur]) else 50

            if h1 < h2 < h3 and rsi_val > 68:  # 3 drives up, overbought
                signals.append({
                    'pattern': '3 Drive (Bearish)',
                    'pattern_zh': '三推形態（做空）',
                    'direction': 'SELL',
                    'strength': 'HIGH',
                    'entry': round(float(close[cur]), 4),
                    'stop': round(h3 + atr_val, 4),
                    'target': round(float(close[cur]) - (h3 - h1), 4),
                    'description': f'三次推高 {h1:.2f}→{h2:.2f}→{h3:.2f}，RSI={rsi_val:.1f} 嚴重超買，反轉信號',
                    'action': '第三推高點附近做空，止損在第三推高點上方1ATR',
                })

            if l1 > l2 > l3 and rsi_val < 32:  # 3 drives down, oversold
                signals.append({
                    'pattern': '3 Drive (Bullish)',
                    'pattern_zh': '三推形態（做多）',
                    'direction': 'BUY',
                    'strength': 'HIGH',
                    'entry': round(float(close[cur]), 4),
                    'stop': round(l3 - atr_val, 4),
                    'target': round(float(close[cur]) + (l1 - l3), 4),
                    'description': f'三次推低 {l1:.2f}→{l2:.2f}→{l3:.2f}，RSI={rsi_val:.1f} 嚴重超賣，反轉信號',
                    'action': '第三推低點附近做多，止損在第三推低點下方1ATR',
                })
    except:
        pass

    # ── 6. MPL Stop Hunt ───────────────────────────────
    try:
        if n > 20:
            atr_val = float(atr[cur]) if not np.isnan(atr[cur]) else 1.0
            cur_close = float(close[cur])
            cur_high = float(high[cur])
            cur_low = float(low[cur])

            # Count touches of resistance in recent bars
            recent_highs = high[-20:-1]
            resistance_level = float(np.percentile(recent_highs, 85))
            touches = sum(1 for h in recent_highs if abs(float(h) - resistance_level) < atr_val * 0.3)

            if touches >= 3 and cur_high > resistance_level and cur_close < resistance_level:
                signals.append({
                    'pattern': 'MPL Stop Hunt (Bearish)',
                    'pattern_zh': 'MPL 止損獵殺（做空）',
                    'direction': 'SELL',
                    'strength': 'HIGH',
                    'entry': round(cur_close, 4),
                    'stop': round(cur_high + atr_val * 0.5, 4),
                    'target': round(float(min(low[-20:-1])), 4),
                    'description': f'阻力位 {resistance_level:.4f} 被觸及 {touches} 次後，假突破獵殺多頭止損',
                    'action': '止損獵殺完成後立即做空，機構完成吸收後反轉',
                })

            recent_lows = low[-20:-1]
            support_level = float(np.percentile(recent_lows, 15))
            touches_s = sum(1 for l in recent_lows if abs(float(l) - support_level) < atr_val * 0.3)

            if touches_s >= 3 and cur_low < support_level and cur_close > support_level:
                signals.append({
                    'pattern': 'MPL Stop Hunt (Bullish)',
                    'pattern_zh': 'MPL 止損獵殺（做多）',
                    'direction': 'BUY',
                    'strength': 'HIGH',
                    'entry': round(cur_close, 4),
                    'stop': round(cur_low - atr_val * 0.5, 4),
                    'target': round(float(max(high[-20:-1])), 4),
                    'description': f'支撐位 {support_level:.4f} 被觸及 {touches_s} 次後，假突破獵殺空頭止損',
                    'action': '止損獵殺完成後立即做多，機構完成吸收後反轉',
                })
    except:
        pass

    return signals


def calc_risk_reward(entry, stop, target):
    """Calculate R:R ratio"""
    risk = abs(entry - stop)
    reward = abs(target - entry)
    if risk == 0:
        return 0
    return round(reward / risk, 2)


def build_ai_prompt(ticker, df, zones, signals, interval_label, account_size, risk_pct):
    """Build a detailed prompt for Claude AI analysis"""
    cur_close = float(df['Close'].iloc[-1])
    prev_close = float(df['Close'].iloc[-2]) if len(df) > 1 else cur_close
    chg_pct = (cur_close - prev_close) / prev_close * 100
    rsi_val = float(df['RSI'].iloc[-1]) if not np.isnan(df['RSI'].iloc[-1]) else 50
    atr_val = float(df['ATR'].iloc[-1]) if not np.isnan(df['ATR'].iloc[-1]) else 0
    macd_val = float(df['MACD'].iloc[-1]) if not np.isnan(df['MACD'].iloc[-1]) else 0
    macd_sig = float(df['MACD_Signal'].iloc[-1]) if not np.isnan(df['MACD_Signal'].iloc[-1]) else 0
    ema20 = float(df['EMA20'].iloc[-1]) if not np.isnan(df['EMA20'].iloc[-1]) else cur_close
    ema50 = float(df['EMA50'].iloc[-1]) if not np.isnan(df['EMA50'].iloc[-1]) else cur_close
    ema200 = float(df['EMA200'].iloc[-1]) if not np.isnan(df['EMA200'].iloc[-1]) else cur_close
    cur_vol = float(df['Volume'].iloc[-1])
    vol_ma = float(df['Vol_MA20'].iloc[-1]) if not np.isnan(df['Vol_MA20'].iloc[-1]) else cur_vol
    vol_ratio = cur_vol / vol_ma if vol_ma > 0 else 1

    supply_zones = [z for z in zones if z['type'] == 'supply']
    demand_zones = [z for z in zones if z['type'] == 'demand']

    signals_text = ""
    if signals:
        for s in signals:
            signals_text += f"\n- {s['pattern_zh']} ({s['pattern']}): 方向={s['direction']}, 強度={s['strength']}, 入場=${s['entry']}, 止損=${s['stop']}, 目標=${s['target']}"
    else:
        signals_text = "\n- 暫未偵測到明確IPA形態"

    supply_text = ", ".join([f"${z['bottom']:.2f}-${z['top']:.2f}" for z in supply_zones[-2:]]) or "無"
    demand_text = ", ".join([f"${z['bottom']:.2f}-${z['top']:.2f}" for z in demand_zones[-2:]]) or "無"

    prompt = f"""你是一位專業的機構價格行為(IPA)交易分析師，精通 Mansor Sapari CMS 的 Institutional Price Action 體系。
請用繁體中文，以專業但易於理解的語言，對以下市場數據進行**詳細綜合分析**，幫助用戶做出交易決策。

## 市場數據（{ticker} | {interval_label}）

**價格資訊：**
- 當前價格：${cur_close:.4f}（較前期 {chg_pct:+.2f}%）
- EMA20：${ema20:.4f} | EMA50：${ema50:.4f} | EMA200：${ema200:.4f}
- 價格 vs EMA結構：{"多頭排列" if cur_close > ema20 > ema50 else "空頭排列" if cur_close < ema20 < ema50 else "混亂整理中"}

**技術指標：**
- RSI(14)：{rsi_val:.1f}（{"超買警告" if rsi_val > 70 else "超賣反彈機會" if rsi_val < 30 else "中性"}）
- MACD：{macd_val:.4f} vs 信號線：{macd_sig:.4f}（{"金叉多頭" if macd_val > macd_sig else "死叉空頭"}）
- ATR(14)：{atr_val:.4f}（{atr_val/cur_close*100:.2f}% 波動率）
- 成交量：{vol_ratio:.2f}x 均量（{"放量" if vol_ratio > 1.3 else "縮量" if vol_ratio < 0.7 else "正常"}）

**供需區域（IPA）：**
- 供應區 Supply Zone：{supply_text}
- 需求區 Demand Zone：{demand_text}

**偵測到的IPA形態：**
{signals_text}

**用戶設定：**
- 賬戶資金：${account_size:,}
- 每筆風險：{risk_pct}%（最大虧損 ${account_size * risk_pct / 100:,.0f}）

---

請按以下結構回覆（必須嚴格按格式，用繁體中文）：

**【一句話結論】**
（用一句話說明目前應該做多、做空還是觀望，要非常明確）

**【市場結構分析】**
（分析EMA排列、趨勢方向、目前在上升/下跌趨勢的哪個位置）

**【IPA形態解讀】**
（解釋目前偵測到的形態對普通用戶意味著什麼，用比喻讓人容易理解）

**【關鍵價位】**
（列出最重要的支撐位和阻力位，說明觸及這些位置時應該怎麼做）

**【具體操作建議】**
（給出清晰的進場條件、止損位置、目標位置，以及注意事項）

**【風險提示】**
（指出目前最大的風險因素，告訴用戶什麼情況下計劃作廢）

請確保語言通俗易懂，避免過多術語，讓剛接觸IPA的用戶也能看懂。"""

    return prompt


def call_claude_analysis(prompt):
    """Deprecated - now using copy-prompt approach"""
    pass



def plot_chart(df, zones, signals, ticker):
    """Build main candlestick chart with zones and signals"""
    display_df = df.tail(120).copy()

    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.6, 0.2, 0.2],
        subplot_titles=('', 'RSI', 'MACD')
    )

    # Candlesticks
    fig.add_trace(go.Candlestick(
        x=display_df.index,
        open=display_df['Open'],
        high=display_df['High'],
        low=display_df['Low'],
        close=display_df['Close'],
        name=ticker,
        increasing_line_color='#00d4aa',
        decreasing_line_color='#ff4757',
        increasing_fillcolor='#00d4aa',
        decreasing_fillcolor='#ff4757',
    ), row=1, col=1)

    # EMAs
    if 'EMA20' in display_df.columns:
        fig.add_trace(go.Scatter(x=display_df.index, y=display_df['EMA20'],
            name='EMA20', line=dict(color='#f5c518', width=1.2), opacity=0.8), row=1, col=1)
    if 'EMA50' in display_df.columns:
        fig.add_trace(go.Scatter(x=display_df.index, y=display_df['EMA50'],
            name='EMA50', line=dict(color='#4dabf7', width=1.2), opacity=0.8), row=1, col=1)
    if 'EMA200' in display_df.columns:
        fig.add_trace(go.Scatter(x=display_df.index, y=display_df['EMA200'],
            name='EMA200', line=dict(color='#ff6b9d', width=1.5, dash='dot'), opacity=0.6), row=1, col=1)

    # Supply/Demand Zones
    chart_start = display_df.index[0]
    chart_end = display_df.index[-1]

    for zone in zones:
        color = 'rgba(255,71,87,0.15)' if zone['type'] == 'supply' else 'rgba(0,212,170,0.15)'
        line_color = '#ff4757' if zone['type'] == 'supply' else '#00d4aa'
        label = 'Supply Zone' if zone['type'] == 'supply' else 'Demand Zone'

        fig.add_hrect(
            y0=zone['bottom'], y1=zone['top'],
            fillcolor=color, opacity=0.6,
            line_width=1, line_color=line_color,
            annotation_text=label,
            annotation_position="top right",
            annotation_font_color=line_color,
            annotation_font_size=9,
            row=1, col=1
        )

    # Signal markers on chart
    for sig in signals:
        if sig['direction'] == 'BUY':
            fig.add_trace(go.Scatter(
                x=[display_df.index[-1]],
                y=[sig['entry']],
                mode='markers+text',
                marker=dict(symbol='triangle-up', size=14, color='#00d4aa'),
                text=['▲ BUY'],
                textposition='bottom center',
                textfont=dict(color='#00d4aa', size=9),
                name=sig['pattern'],
                showlegend=False
            ), row=1, col=1)
        else:
            fig.add_trace(go.Scatter(
                x=[display_df.index[-1]],
                y=[sig['entry']],
                mode='markers+text',
                marker=dict(symbol='triangle-down', size=14, color='#ff4757'),
                text=['▼ SELL'],
                textposition='top center',
                textfont=dict(color='#ff4757', size=9),
                name=sig['pattern'],
                showlegend=False
            ), row=1, col=1)

    # RSI
    if 'RSI' in display_df.columns:
        fig.add_trace(go.Scatter(x=display_df.index, y=display_df['RSI'],
            name='RSI', line=dict(color='#f5c518', width=1.5)), row=2, col=1)
        fig.add_hline(y=70, line_color='#ff4757', line_width=1, line_dash='dot', row=2, col=1)
        fig.add_hline(y=30, line_color='#00d4aa', line_width=1, line_dash='dot', row=2, col=1)
        fig.add_hline(y=50, line_color='#6b7a99', line_width=0.5, line_dash='dot', row=2, col=1)

    # MACD
    if 'MACD' in display_df.columns:
        macd_colors = ['#00d4aa' if v >= 0 else '#ff4757' for v in display_df['MACD_Hist']]
        fig.add_trace(go.Bar(x=display_df.index, y=display_df['MACD_Hist'],
            name='Histogram', marker_color=macd_colors, opacity=0.7), row=3, col=1)
        fig.add_trace(go.Scatter(x=display_df.index, y=display_df['MACD'],
            name='MACD', line=dict(color='#4dabf7', width=1.2)), row=3, col=1)
        fig.add_trace(go.Scatter(x=display_df.index, y=display_df['MACD_Signal'],
            name='Signal', line=dict(color='#f5c518', width=1.2)), row=3, col=1)

    fig.update_layout(
        paper_bgcolor='#0a0e1a',
        plot_bgcolor='#111827',
        font=dict(family='JetBrains Mono', color='#e8eaf0', size=10),
        xaxis_rangeslider_visible=False,
        legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(size=9)),
        margin=dict(l=10, r=10, t=30, b=10),
        height=650,
    )
    fig.update_xaxes(
        gridcolor='#1e2d4a', showgrid=True, gridwidth=0.5,
        tickfont=dict(size=9), zeroline=False
    )
    fig.update_yaxes(
        gridcolor='#1e2d4a', showgrid=True, gridwidth=0.5,
        tickfont=dict(size=9), zeroline=False
    )
    # Subplot titles styling
    for ann in fig.layout.annotations:
        ann.font.color = '#6b7a99'
        ann.font.size = 9

    return fig


def get_market_bias(df):
    """Overall market bias based on EMA structure"""
    if len(df) < 50:
        return "NEUTRAL", "#4dabf7"
    c = float(df['Close'].iloc[-1])
    e20 = float(df['EMA20'].iloc[-1])
    e50 = float(df['EMA50'].iloc[-1])
    e200 = float(df['EMA200'].iloc[-1]) if not np.isnan(df['EMA200'].iloc[-1]) else e50

    if c > e20 > e50 > e200:
        return "強烈看多 BULLISH", "#00d4aa"
    elif c > e20 > e50:
        return "看多 BULLISH", "#00d4aa"
    elif c < e20 < e50 < e200:
        return "強烈看空 BEARISH", "#ff4757"
    elif c < e20 < e50:
        return "看空 BEARISH", "#ff4757"
    else:
        return "中性 NEUTRAL", "#f5c518"


# ─── IPA Pattern Reference Data ───────────────────────────────────────────────
IPA_PATTERNS = {
    "QM 系列": [
        {"name": "QM Quick Retest", "zh": "QM 快速回測",
         "signal": "SELL", "desc": "HH→LL後價格快速回測QML阻力，RSI偏高時做空", "rr": "1:2+"},
        {"name": "QM Late Retest", "zh": "QM 遲來回測",
         "signal": "SELL", "desc": "與Quick Retest相同，但回測延遲出現", "rr": "1:2+"},
        {"name": "QM Re-Entry", "zh": "QM 再入場",
         "signal": "SELL/BUY", "desc": "小QML先反彈再測試主QML，提供第二次入場機會", "rr": "1:3+"},
        {"name": "Continuation QM", "zh": "延續型QM",
         "signal": "趨勢方向", "desc": "QML作為延續趨勢的確認點，順勢交易", "rr": "1:2"},
        {"name": "Ignored QM (IQM)", "zh": "被忽略的QM",
         "signal": "等待", "desc": "價格忽略QML繼續運行，等待Fakeout確認後再入場", "rr": "1:2"},
    ],
    "Fakeout 系列": [
        {"name": "Fakeout V1 (Default)", "zh": "標準假突破",
         "signal": "反向入場", "desc": "突破前高/低後迅速收回，追蹤假突破方向的反向交易", "rr": "1:2"},
        {"name": "Fakeout V2 (SR Flip)", "zh": "SR翻轉假突破",
         "signal": "BUY/SELL", "desc": "阻力翻支撐(做多) / 支撐翻阻力(做空)", "rr": "1:2.5"},
        {"name": "Fakeout V3 (Diamond)", "zh": "鑽石假突破",
         "signal": "反向入場", "desc": "QM頭部與R1/R2處於同一水平，完成鑽石形態後入場", "rr": "1:3"},
    ],
    "Flag 旗形": [
        {"name": "Flag B", "zh": "B旗形",
         "signal": "BUY/SELL", "desc": "Flag Limit=Supply(空)/Demand(多)，S/R1/R2標記旗形結構", "rr": "1:2"},
        {"name": "Flag A + Flag B", "zh": "複合旗形",
         "signal": "BUY/SELL", "desc": "A旗初步，B旗確認，Engulf/LL為最終入場信號", "rr": "1:3+"},
    ],
    "其他形態": [
        {"name": "MPL Stop Hunt", "zh": "MPL 止損獵殺",
         "signal": "反向入場", "desc": "多次觸及同一水平後止損獵殺，機構吸收完成後反轉", "rr": "1:2+"},
        {"name": "Compression (CP)", "zh": "壓縮形態",
         "signal": "突破方向", "desc": "波幅收縮蓄勢，等待突破方向確認後順向入場", "rr": "1:3"},
        {"name": "3 Drive", "zh": "三推形態",
         "signal": "反向入場", "desc": "三浪推進後反轉，第三推配合RSI超買/超賣確認", "rr": "1:2"},
        {"name": "V Twin", "zh": "雙V形",
         "signal": "BUY/SELL", "desc": "雙底/雙頂水平對齊，第二個V確認後入場", "rr": "1:2"},
        {"name": "Can-Can + Fakeout", "zh": "鋸齒+假突破",
         "signal": "反向入場", "desc": "長時間橫盤後假突破LQ區域，Fake Supply/Demand後反轉", "rr": "1:2.5"},
        {"name": "Double SSR", "zh": "雙重支撐/阻力",
         "signal": "BUY/SELL", "desc": "三次測試同一支撐/阻力後突破，多點確認可靠性高", "rr": "1:2"},
        {"name": "Ruler (Pembaris)", "zh": "尺形態",
         "signal": "等距預測", "desc": "利用等距波動1-5點預測下一支撐/阻力位", "rr": "1:2"},
    ]
}


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="section-header">⚙ 系統設定</div>', unsafe_allow_html=True)

    ticker = st.text_input("股票代碼 / Ticker", value="TSLA", placeholder="TSLA, NVDA, SPY...").upper()

    period_opts = {"5天": "5d", "1個月": "1mo", "3個月": "3mo", "6個月": "6mo", "1年": "1y"}
    period_label = st.selectbox("時間範圍", list(period_opts.keys()), index=2)
    period = period_opts[period_label]

    interval_opts = {"1分鐘": "1m", "5分鐘": "5m", "15分鐘": "15m", "30分鐘": "30m", "1小時": "1h", "日線": "1d", "週線": "1wk"}
    interval_label = st.selectbox("K線週期", list(interval_opts.keys()), index=4)
    interval = interval_opts[interval_label]

    st.markdown('<div class="section-header">💰 風險管理</div>', unsafe_allow_html=True)
    account_size = st.number_input("賬戶資金 ($)", min_value=100, max_value=10000000, value=10000, step=1000)
    risk_pct = st.slider("每筆風險 (%)", min_value=0.5, max_value=5.0, value=1.0, step=0.5)
    risk_amount = account_size * risk_pct / 100

    st.markdown(f"""
    <div class="metric-card">
        <h4>每筆最大虧損</h4>
        <div class="value red">${risk_amount:,.0f}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-header">🔍 信號過濾</div>', unsafe_allow_html=True)
    min_rr = st.slider("最低 R:R 比率", 1.0, 5.0, 2.0, 0.5)
    show_buy = st.checkbox("顯示做多信號", value=True)
    show_sell = st.checkbox("顯示做空信號", value=True)

    analyze_btn = st.button("🔄 分析市場", use_container_width=True, type="primary")

# ─── Main Content ──────────────────────────────────────────────────────────────

tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 市場分析", "🎯 IPA 信號", "🤖 AI 分析師", "📚 形態手冊", "🧮 交易計算器"])

# ─── Tab 1: Market Analysis ────────────────────────────────────────────────────
with tab1:
    if analyze_btn or 'df' not in st.session_state or st.session_state.get('last_ticker') != ticker:
        with st.spinner(f"正在讀取 {ticker} 市場數據..."):
            df = fetch_data(ticker, period, interval)
            if df is not None and len(df) > 30:
                df = calc_indicators(df)
                st.session_state['df'] = df
                st.session_state['last_ticker'] = ticker
            else:
                st.error("❌ 無法獲取數據，請檢查股票代碼或網絡連接")
                st.stop()

    df = st.session_state.get('df')
    if df is None:
        st.info("👈 請在左側輸入股票代碼並點擊「分析市場」")
        st.stop()

    # Market Summary
    cur_close = float(df['Close'].iloc[-1])
    prev_close = float(df['Close'].iloc[-2]) if len(df) > 1 else cur_close
    chg = cur_close - prev_close
    chg_pct = chg / prev_close * 100
    cur_vol = float(df['Volume'].iloc[-1])
    vol_ma = float(df['Vol_MA20'].iloc[-1]) if not np.isnan(df['Vol_MA20'].iloc[-1]) else cur_vol
    rsi_val = float(df['RSI'].iloc[-1]) if not np.isnan(df['RSI'].iloc[-1]) else 50
    atr_val = float(df['ATR'].iloc[-1]) if not np.isnan(df['ATR'].iloc[-1]) else 0
    bias, bias_color = get_market_bias(df)

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        color_cls = "green" if chg >= 0 else "red"
        arrow = "▲" if chg >= 0 else "▼"
        st.markdown(f"""
        <div class="metric-card">
            <h4>{ticker} 當前價格</h4>
            <div class="value {color_cls}">${cur_close:,.4f}</div>
            <small style="color:{'#00d4aa' if chg>=0 else '#ff4757'}">{arrow} {chg:+.4f} ({chg_pct:+.2f}%)</small>
        </div>""", unsafe_allow_html=True)
    with col2:
        rsi_cls = "red" if rsi_val > 70 else "green" if rsi_val < 30 else "gold"
        rsi_label = "超買" if rsi_val > 70 else "超賣" if rsi_val < 30 else "中性"
        st.markdown(f"""
        <div class="metric-card">
            <h4>RSI (14)</h4>
            <div class="value {rsi_cls}">{rsi_val:.1f}</div>
            <small style="color:#6b7a99">{rsi_label}</small>
        </div>""", unsafe_allow_html=True)
    with col3:
        vol_ratio = cur_vol / vol_ma if vol_ma > 0 else 1
        vol_cls = "green" if vol_ratio > 1.5 else "gold" if vol_ratio > 1 else "blue"
        st.markdown(f"""
        <div class="metric-card">
            <h4>成交量比率</h4>
            <div class="value {vol_cls}">{vol_ratio:.2f}x</div>
            <small style="color:#6b7a99">vs 20MA</small>
        </div>""", unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <h4>ATR (14)</h4>
            <div class="value blue">{atr_val:.4f}</div>
            <small style="color:#6b7a99">{atr_val/cur_close*100:.2f}% of price</small>
        </div>""", unsafe_allow_html=True)
    with col5:
        st.markdown(f"""
        <div class="metric-card">
            <h4>市場偏向</h4>
            <div class="value" style="color:{bias_color}; font-size:1rem">{bias}</div>
        </div>""", unsafe_allow_html=True)

    # Chart
    zones = detect_supply_demand_zones(df)
    signals = detect_ipa_patterns(df)

    fig = plot_chart(df, zones, signals, ticker)
    st.plotly_chart(fig, use_container_width=True)

    # Zone Summary
    if zones:
        st.markdown('<div class="section-header">🔴🟢 供需區域</div>', unsafe_allow_html=True)
        zcols = st.columns(min(len(zones), 4))
        for i, z in enumerate(zones[-4:]):
            with zcols[i % 4]:
                ztype = "Supply Zone 供應區" if z['type'] == 'supply' else "Demand Zone 需求區"
                zcolor = "red" if z['type'] == 'supply' else "green"
                st.markdown(f"""
                <div class="metric-card" style="border-color:{'#ff4757' if z['type']=='supply' else '#00d4aa'}">
                    <h4>{ztype}</h4>
                    <div class="value {zcolor}" style="font-size:1rem">{z['top']:.4f}</div>
                    <small style="color:#6b7a99">↕ {z['bottom']:.4f}</small>
                </div>""", unsafe_allow_html=True)

    # ── AI Prompt Generator ───────────────────────────────────────────────────
    st.markdown('<div class="section-header">🤖 AI 分析 Prompt 生成器</div>', unsafe_allow_html=True)
    st.markdown("""
    <p style="color:#6b7a99; font-size:0.82rem; margin-bottom:0.8rem">
    點擊下方按鈕，系統自動整合所有市場數據生成分析 Prompt，
    複製後貼到 <strong style="color:#e8eaf0">Claude.ai</strong> 或 <strong style="color:#e8eaf0">ChatGPT</strong> 即可獲得完整白話文分析。
    </p>""", unsafe_allow_html=True)

    col_ai1, col_ai2 = st.columns([1, 3])
    with col_ai1:
        quick_ai_btn = st.button("📋 生成分析 Prompt", use_container_width=True, type="primary", key="quick_ai")
    with col_ai2:
        st.markdown("""
        <div style="color:#6b7a99; font-size:0.78rem; padding-top:0.6rem; font-family:'JetBrains Mono'">
        💡 生成後複製 → 貼到 Claude.ai / ChatGPT → 獲得完整白話文操作建議（免費）
        </div>""", unsafe_allow_html=True)

    if quick_ai_btn:
        zones_q = detect_supply_demand_zones(df)
        signals_q = detect_ipa_patterns(df)
        prompt = build_ai_prompt(ticker, df, zones_q, signals_q, interval_label, account_size, risk_pct)
        st.session_state['quick_prompt'] = prompt
        st.session_state['quick_prompt_ticker'] = ticker

    if 'quick_prompt' in st.session_state and st.session_state.get('quick_prompt_ticker') == ticker:
        prompt_text = st.session_state['quick_prompt']
        st.markdown("""
        <div class="ai-summary-box">
            <div class="ai-badge">⬡ PROMPT 已生成 · 請複製後貼到 AI 工具</div>
            <div style="display:flex; gap:1rem; margin-bottom:1rem; flex-wrap:wrap">
                <a href="https://claude.ai" target="_blank" style="
                    background:rgba(245,197,24,0.15); border:1px solid #f5c518;
                    color:#f5c518; padding:0.4rem 1rem; border-radius:20px;
                    font-family:'JetBrains Mono'; font-size:0.75rem; text-decoration:none;
                    letter-spacing:1px">
                    🔗 開啟 Claude.ai
                </a>
                <a href="https://chatgpt.com" target="_blank" style="
                    background:rgba(77,171,247,0.15); border:1px solid #4dabf7;
                    color:#4dabf7; padding:0.4rem 1rem; border-radius:20px;
                    font-family:'JetBrains Mono'; font-size:0.75rem; text-decoration:none;
                    letter-spacing:1px">
                    🔗 開啟 ChatGPT
                </a>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.text_area(
            "📋 複製以下完整 Prompt：",
            value=prompt_text,
            height=200,
            key="quick_prompt_display"
        )
        st.caption("👆 點擊文字框 → Ctrl+A 全選 → Ctrl+C 複製 → 貼到 Claude.ai 或 ChatGPT")



# ─── Tab 2: IPA Signals ────────────────────────────────────────────────────────
with tab2:
    df = st.session_state.get('df')
    if df is None:
        st.info("👈 請先在「市場分析」頁面加載數據")
        st.stop()

    signals = detect_ipa_patterns(df)
    zones = detect_supply_demand_zones(df)
    cur_close = float(df['Close'].iloc[-1])
    atr_val = float(df['ATR'].iloc[-1]) if not np.isnan(df['ATR'].iloc[-1]) else 1.0

    # Filter signals
    filtered = []
    for s in signals:
        if not show_buy and s['direction'] == 'BUY':
            continue
        if not show_sell and s['direction'] == 'SELL':
            continue
        rr = calc_risk_reward(s['entry'], s['stop'], s['target'])
        if rr >= min_rr:
            s['rr'] = rr
            filtered.append(s)

    st.markdown(f'<div class="section-header">🎯 偵測到 {len(filtered)} 個 IPA 信號</div>', unsafe_allow_html=True)

    if not filtered:
        st.markdown("""
        <div class="signal-card neutral">
            <div class="signal-title">⏳ 暫無符合條件的信號</div>
            <p style="color:#6b7a99; font-size:0.85rem; margin:0.5rem 0 0 0">
            當前市場未見明確IPA形態。建議：<br>
            • 降低最低R:R要求<br>
            • 切換到更高/更低時間週期<br>
            • 等待價格接近Supply/Demand Zone
            </p>
        </div>
        """, unsafe_allow_html=True)
    else:
        for sig in filtered:
            direction = sig['direction']
            css_class = "bullish" if direction == "BUY" else "bearish"
            badge_class = "badge-buy" if direction == "BUY" else "badge-sell"
            icon = "🟢" if direction == "BUY" else "🔴"
            strength_color = "#f5c518" if sig['strength'] == "HIGH" else "#4dabf7"

            rr = sig.get('rr', 0)
            risk_per_share = abs(sig['entry'] - sig['stop'])
            shares = int(risk_amount / risk_per_share) if risk_per_share > 0 else 0
            potential_profit = shares * abs(sig['target'] - sig['entry'])

            st.markdown(f"""
            <div class="signal-card {css_class}">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.8rem">
                    <div>
                        <span class="signal-badge {badge_class}">{icon} {direction}</span>
                        &nbsp;&nbsp;
                        <span style="color:{strength_color}; font-size:0.75rem; font-family:'JetBrains Mono'; font-weight:700">
                            {'⭐⭐⭐ HIGH' if sig['strength']=='HIGH' else '⭐⭐ MEDIUM'}
                        </span>
                    </div>
                    <span style="color:#6b7a99; font-size:0.75rem; font-family:'JetBrains Mono'">R:R = {rr}:1</span>
                </div>
                <div class="signal-title" style="color:{'#00d4aa' if direction=='BUY' else '#ff4757'}">
                    {sig['pattern_zh']} <span style="color:#6b7a99; font-weight:400">({sig['pattern']})</span>
                </div>
                <p style="color:#a0aec0; font-size:0.82rem; margin:0.5rem 0">{sig['description']}</p>
                <table class="trade-table" style="margin-top:0.8rem">
                    <tr>
                        <th>入場價</th><th>止損位</th><th>目標位</th><th>建議手數</th><th>預期盈利</th>
                    </tr>
                    <tr>
                        <td style="color:#f5c518">${sig['entry']:,.4f}</td>
                        <td style="color:#ff4757">${sig['stop']:,.4f}</td>
                        <td style="color:#00d4aa">${sig['target']:,.4f}</td>
                        <td style="color:#4dabf7">{shares} 股</td>
                        <td style="color:#00d4aa">${potential_profit:,.0f}</td>
                    </tr>
                </table>
                <div style="background:rgba(0,0,0,0.3); border-radius:6px; padding:0.6rem; margin-top:0.8rem">
                    <span style="color:#f5c518; font-size:0.72rem; font-family:'JetBrains Mono'; letter-spacing:1px">💡 操作建議：</span>
                    <span style="color:#a0aec0; font-size:0.78rem"> {sig['action']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # General Trade Context
    st.markdown('<div class="section-header">📋 整體交易情境</div>', unsafe_allow_html=True)
    bias, bias_color = get_market_bias(df)
    rsi_v = float(df['RSI'].iloc[-1]) if not np.isnan(df['RSI'].iloc[-1]) else 50
    rsi_context = "RSI超買(>70)，謹慎做多" if rsi_v > 70 else "RSI超賣(<30)，謹慎做空" if rsi_v < 30 else "RSI中性，雙向均可"

    supply_zones = [z for z in zones if z['type'] == 'supply']
    demand_zones = [z for z in zones if z['type'] == 'demand']
    nearest_supply = min(supply_zones, key=lambda z: abs(z['bottom'] - cur_close), default=None) if supply_zones else None
    nearest_demand = min(demand_zones, key=lambda z: abs(z['top'] - cur_close), default=None) if demand_zones else None

    col_a, col_b = st.columns(2)
    with col_a:
        supply_text = f"${nearest_supply['bottom']:.4f} - ${nearest_supply['top']:.4f}" if nearest_supply else "未偵測"
        st.markdown(f"""
        <div class="metric-card" style="border-color:#ff4757">
            <h4>最近供應區 (做空目標)</h4>
            <div class="value red" style="font-size:1.1rem">{supply_text}</div>
        </div>""", unsafe_allow_html=True)
    with col_b:
        demand_text = f"${nearest_demand['bottom']:.4f} - ${nearest_demand['top']:.4f}" if nearest_demand else "未偵測"
        st.markdown(f"""
        <div class="metric-card" style="border-color:#00d4aa">
            <h4>最近需求區 (做多目標)</h4>
            <div class="value green" style="font-size:1.1rem">{demand_text}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div class="signal-card neutral" style="margin-top:0.5rem">
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:1rem">
            <div><span style="color:#6b7a99;font-size:0.75rem">趨勢偏向</span><br>
                <span style="color:{bias_color}; font-weight:700">{bias}</span></div>
            <div><span style="color:#6b7a99;font-size:0.75rem">RSI狀態</span><br>
                <span style="color:#f5c518; font-weight:700">{rsi_context}</span></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ─── Tab 3: AI Analyst (Prompt Generator) ────────────────────────────────────
with tab3:
    df = st.session_state.get('df')
    if df is None:
        st.info("👈 請先在「市場分析」頁面加載數據")
        st.stop()

    st.markdown('<div class="section-header">🤖 AI 分析 Prompt 生成器</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="ai-summary-box" style="border-color:#1e2d4a; margin-bottom:1.5rem">
        <div class="ai-badge">⬡ 免費使用 · 無需 API KEY</div>
        <p style="color:#a0aec0; font-size:0.85rem; margin:0.5rem 0 0 0; line-height:1.9">
        系統自動讀取當前所有市場數據（價格、指標、IPA形態、供需區域），幫你生成一條<strong style="color:#e8eaf0">完整的分析 Prompt</strong>。<br>
        你只需複製 → 貼到 <strong style="color:#f5c518">Claude.ai</strong> 或 <strong style="color:#4dabf7">ChatGPT</strong> → 即可獲得詳細白話文操作建議，完全免費。
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Options
    col_mode1, col_mode2 = st.columns(2)
    with col_mode1:
        analysis_lang = st.radio("回覆語言", ["繁體中文", "English"], horizontal=True)
    with col_mode2:
        analysis_depth = st.radio("分析深度", ["快速摘要", "詳細深度分析"], horizontal=True)

    st.markdown('<div class="section-header">💬 額外問題（選填）</div>', unsafe_allow_html=True)
    custom_q = st.text_area(
        "",
        placeholder="例如：我已持有多倉，現在應該加倉還是平倉？\n或：這個形態歷史成功率高嗎？\n或：今天有什麼宏觀風險需要注意？",
        height=90,
        label_visibility="collapsed"
    )

    gen_btn = st.button("📋 生成完整分析 Prompt", use_container_width=True, type="primary", key="full_ai")

    if gen_btn:
        zones_ai = detect_supply_demand_zones(df)
        signals_ai = detect_ipa_patterns(df)
        base_prompt = build_ai_prompt(ticker, df, zones_ai, signals_ai, interval_label, account_size, risk_pct)

        lang_instr = "" if analysis_lang == "繁體中文" else "\n\nPlease respond entirely in English."
        depth_instr = "\n\n請給出簡潔快速摘要，每個部分不超過3句話，重點突出最重要的操作建議。" if analysis_depth == "快速摘要" else "\n\n請給出非常詳細深度的分析，每個部分都要充分展開，包含具體數字和操作細節。"
        custom_instr = f"\n\n**我的額外問題：** {custom_q.strip()}" if custom_q.strip() else ""

        full_prompt = base_prompt + lang_instr + depth_instr + custom_instr
        st.session_state['ai_full_prompt'] = full_prompt
        st.session_state['ai_full_ticker'] = ticker

    if 'ai_full_prompt' in st.session_state and st.session_state.get('ai_full_ticker') == ticker:
        prompt_ready = st.session_state['ai_full_prompt']

        st.markdown("""
        <div class="ai-summary-box">
            <div class="ai-badge">✅ PROMPT 已生成 · 共 3 步驟完成分析</div>
            <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:1rem; margin:1rem 0; text-align:center">
                <div style="background:rgba(0,0,0,0.3); border-radius:8px; padding:0.8rem">
                    <div style="font-size:1.5rem">①</div>
                    <div style="color:#f5c518; font-family:'JetBrains Mono'; font-size:0.72rem; margin-top:0.3rem">複製下方 Prompt</div>
                </div>
                <div style="background:rgba(0,0,0,0.3); border-radius:8px; padding:0.8rem">
                    <div style="font-size:1.5rem">②</div>
                    <div style="color:#f5c518; font-family:'JetBrains Mono'; font-size:0.72rem; margin-top:0.3rem">開啟 AI 工具</div>
                </div>
                <div style="background:rgba(0,0,0,0.3); border-radius:8px; padding:0.8rem">
                    <div style="font-size:1.5rem">③</div>
                    <div style="color:#f5c518; font-family:'JetBrains Mono'; font-size:0.72rem; margin-top:0.3rem">貼上 → 獲得分析</div>
                </div>
            </div>
            <div style="display:flex; gap:0.8rem; flex-wrap:wrap">
                <a href="https://claude.ai/new" target="_blank" style="
                    background:rgba(245,197,24,0.15); border:1px solid #f5c518;
                    color:#f5c518; padding:0.5rem 1.2rem; border-radius:6px;
                    font-family:'JetBrains Mono'; font-size:0.78rem; text-decoration:none;
                    letter-spacing:1px; font-weight:700">
                    ⬡ 開啟 Claude.ai（推薦）
                </a>
                <a href="https://chatgpt.com" target="_blank" style="
                    background:rgba(77,171,247,0.15); border:1px solid #4dabf7;
                    color:#4dabf7; padding:0.5rem 1.2rem; border-radius:6px;
                    font-family:'JetBrains Mono'; font-size:0.78rem; text-decoration:none;
                    letter-spacing:1px; font-weight:700">
                    🔗 開啟 ChatGPT
                </a>
                <a href="https://gemini.google.com" target="_blank" style="
                    background:rgba(0,212,170,0.1); border:1px solid #00d4aa;
                    color:#00d4aa; padding:0.5rem 1.2rem; border-radius:6px;
                    font-family:'JetBrains Mono'; font-size:0.78rem; text-decoration:none;
                    letter-spacing:1px; font-weight:700">
                    🔗 開啟 Gemini
                </a>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("**📋 完整分析 Prompt（點擊框內 → Ctrl+A → Ctrl+C 複製）：**")
        st.text_area(
            "",
            value=prompt_ready,
            height=380,
            key="full_prompt_display",
            label_visibility="collapsed"
        )

        char_count = len(prompt_ready)
        st.markdown(f"""
        <div style="display:flex; justify-content:space-between; margin-top:0.3rem">
            <span style="color:#6b7a99; font-size:0.75rem; font-family:'JetBrains Mono'">
                📊 Prompt 長度：{char_count:,} 字元 · 包含完整市場數據
            </span>
            <span style="color:#6b7a99; font-size:0.75rem; font-family:'JetBrains Mono'">
                ✅ Claude.ai 免費版可直接使用
            </span>
        </div>
        """, unsafe_allow_html=True)

        # Preview: what AI will analyze
        st.markdown('<div class="section-header">📊 Prompt 包含的數據摘要</div>', unsafe_allow_html=True)
        cur_c = float(df['Close'].iloc[-1])
        rsi_v = float(df['RSI'].iloc[-1]) if not np.isnan(df['RSI'].iloc[-1]) else 50
        atr_v = float(df['ATR'].iloc[-1]) if not np.isnan(df['ATR'].iloc[-1]) else 0
        zones_preview = detect_supply_demand_zones(df)
        sigs_preview = detect_ipa_patterns(df)
        supply_n = len([z for z in zones_preview if z['type'] == 'supply'])
        demand_n = len([z for z in zones_preview if z['type'] == 'demand'])

        preview_cols = st.columns(4)
        items = [
            ("股票", ticker, "gold"),
            ("IPA形態偵測", f"{len(sigs_preview)} 個", "blue"),
            ("供應區", f"{supply_n} 個", "red"),
            ("需求區", f"{demand_n} 個", "green"),
        ]
        for col, (label, val, color) in zip(preview_cols, items):
            with col:
                st.markdown(f"""
                <div class="metric-card">
                    <h4>{label}</h4>
                    <div class="value {color}" style="font-size:1.1rem">{val}</div>
                </div>""", unsafe_allow_html=True)

        st.markdown(f"""
        <div class="signal-card neutral" style="margin-top:0.5rem">
            <div style="font-family:'JetBrains Mono'; font-size:0.78rem; color:#6b7a99; line-height:2">
            Prompt 包含：價格 ${cur_c:.4f} · RSI {rsi_v:.1f} · ATR {atr_v:.4f} ·
            EMA20/50/200 · MACD · 成交量比率 · 所有供需區域 · IPA形態信號 · 賬戶風險設定
            </div>
        </div>
        """, unsafe_allow_html=True)

    elif not gen_btn:
        st.markdown("""
        <div style="text-align:center; padding:3rem 2rem; color:#6b7a99">
            <div style="font-size:3rem; margin-bottom:1rem">📋</div>
            <div style="font-family:'JetBrains Mono'; font-size:0.85rem; letter-spacing:2px">
                等待生成 Prompt<br>
                <span style="font-size:0.75rem; opacity:0.6">點擊上方按鈕，系統自動整合所有數據</span>
            </div>
        </div>
        """, unsafe_allow_html=True)



# ─── Tab 4: Pattern Reference ──────────────────────────────────────────────────
with tab4:
    st.markdown('<div class="section-header">📚 IPA 形態完整手冊</div>', unsafe_allow_html=True)
    st.markdown("""
    <p style="color:#6b7a99; font-size:0.82rem; margin-bottom:1.5rem">
    基於 Mansor Sapari (CMS) Institutional Price Action 體系。所有形態均源自機構行為邏輯，重點在於識別機構建倉/平倉的區域。
    </p>""", unsafe_allow_html=True)

    for category, patterns in IPA_PATTERNS.items():
        st.markdown(f'<div class="section-header">▸ {category}</div>', unsafe_allow_html=True)
        cols = st.columns(2)
        for i, p in enumerate(patterns):
            with cols[i % 2]:
                sig_color = "#00d4aa" if "BUY" in p['signal'] and "SELL" not in p['signal'] else "#ff4757" if p['signal'] == "SELL" else "#f5c518"
                st.markdown(f"""
                <div class="pattern-box">
                    <div class="pattern-name">{p['name']}</div>
                    <div style="color:#a0aec0; font-size:0.8rem; margin:0.2rem 0">{p['zh']}</div>
                    <div class="pattern-desc">{p['desc']}</div>
                    <div style="margin-top:0.6rem; display:flex; gap:0.5rem; align-items:center">
                        <span style="color:{sig_color}; font-size:0.72rem; font-family:'JetBrains Mono'; font-weight:700">
                            {p['signal']}
                        </span>
                        <span style="color:#6b7a99; font-size:0.72rem; font-family:'JetBrains Mono'">
                            目標 R:R {p['rr']}
                        </span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # Core Trading Logic
    st.markdown('<div class="section-header">🔑 核心交易邏輯流程</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="signal-card neutral">
        <div style="font-family:'JetBrains Mono'; font-size:0.85rem; line-height:2.2; color:#a0aec0">
            <span style="color:#f5c518">1.</span> 識別形態 IPA Pattern →
            <span style="color:#f5c518">2.</span> 確認Supply/Demand Zone →
            <span style="color:#f5c518">3.</span> 等待Stop Hunt信號 →
            <span style="color:#f5c518">4.</span> 確認Fakeout / Engulf K線 →
            <span style="color:#f5c518">5.</span> 入場 + 設止損 →
            <span style="color:#f5c518">6.</span> 分批獲利了結
        </div>
        <hr style="border-color:#1e2d4a; margin:1rem 0">
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:1rem; font-size:0.8rem">
            <div>
                <div style="color:#ff4757; font-weight:700; margin-bottom:0.5rem">做空條件 ▼</div>
                <div style="color:#a0aec0; line-height:1.8">
                • 觸及Supply Zone<br>
                • Fakeout突破阻力後收回<br>
                • Engulf前高後反轉<br>
                • Stop Hunt at Supply<br>
                • QML作阻力確認
                </div>
            </div>
            <div>
                <div style="color:#00d4aa; font-weight:700; margin-bottom:0.5rem">做多條件 ▲</div>
                <div style="color:#a0aec0; line-height:1.8">
                • 觸及Demand Zone<br>
                • Fakeout突破支撐後收回<br>
                • Engulf前低後反轉<br>
                • Stop Hunt at Demand<br>
                • QML作支撐確認
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ─── Tab 5: Trade Calculator ───────────────────────────────────────────────────
with tab5:
    st.markdown('<div class="section-header">🧮 交易計算器</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("**入場參數**")
        calc_entry = st.number_input("入場價格 Entry", value=float(st.session_state.get('df', pd.DataFrame({'Close': [100]}))['Close'].iloc[-1]) if st.session_state.get('df') is not None else 100.0, format="%.4f")
        calc_stop = st.number_input("止損價格 Stop Loss", value=round(calc_entry * 0.97, 4), format="%.4f")
        calc_target = st.number_input("目標價格 Take Profit", value=round(calc_entry * 1.06, 4), format="%.4f")
        calc_account = st.number_input("賬戶資金 Account Size ($)", value=float(account_size), step=1000.0)
        calc_risk = st.slider("風險比例 Risk %", 0.5, 5.0, float(risk_pct), 0.5)

    with col2:
        risk_per_trade = calc_account * calc_risk / 100
        risk_per_share = abs(calc_entry - calc_stop)
        reward_per_share = abs(calc_target - calc_entry)
        rr_ratio = reward_per_share / risk_per_share if risk_per_share > 0 else 0
        shares_to_buy = int(risk_per_trade / risk_per_share) if risk_per_share > 0 else 0
        total_position = shares_to_buy * calc_entry
        potential_profit = shares_to_buy * reward_per_share
        position_pct = total_position / calc_account * 100 if calc_account > 0 else 0

        direction_color = "#00d4aa" if calc_target > calc_entry else "#ff4757"
        direction = "做多 LONG ▲" if calc_target > calc_entry else "做空 SHORT ▼"

        st.markdown(f"""
        <div class="signal-card {'bullish' if calc_target > calc_entry else 'bearish'}">
            <div class="signal-title" style="color:{direction_color}">{direction}</div>
            <br>
            <table class="trade-table">
                <tr><th>參數</th><th>數值</th></tr>
                <tr><td>風險金額</td><td style="color:#ff4757">${risk_per_trade:,.0f}</td></tr>
                <tr><td>每股風險</td><td style="color:#ff4757">${risk_per_share:.4f}</td></tr>
                <tr><td>每股回報</td><td style="color:#00d4aa">${reward_per_share:.4f}</td></tr>
                <tr><td>R:R 比率</td><td style="color:{'#00d4aa' if rr_ratio>=2 else '#f5c518'}">1 : {rr_ratio:.2f}</td></tr>
                <tr><td>建議股數</td><td style="color:#4dabf7">{shares_to_buy:,} 股</td></tr>
                <tr><td>倉位總值</td><td style="color:#4dabf7">${total_position:,.0f}</td></tr>
                <tr><td>佔資金比</td><td style="color:{'#ff4757' if position_pct>30 else '#f5c518'}">{position_pct:.1f}%</td></tr>
                <tr><td>預期盈利</td><td style="color:#00d4aa">${potential_profit:,.0f}</td></tr>
            </table>
        </div>
        """, unsafe_allow_html=True)

        if rr_ratio >= 2:
            st.success(f"✅ R:R = {rr_ratio:.2f}:1，符合最低交易要求（≥2:1）")
        elif rr_ratio >= 1:
            st.warning(f"⚠️ R:R = {rr_ratio:.2f}:1，比率偏低，考慮調整目標位")
        else:
            st.error(f"❌ R:R = {rr_ratio:.2f}:1，此交易不值得冒險")

    # Breakeven & Partial Profit
    st.markdown('<div class="section-header">📐 分批獲利計劃</div>', unsafe_allow_html=True)
    tp1 = calc_entry + (calc_target - calc_entry) * 0.382 if calc_target > calc_entry else calc_entry - (calc_entry - calc_target) * 0.382
    tp2 = calc_entry + (calc_target - calc_entry) * 0.618 if calc_target > calc_entry else calc_entry - (calc_entry - calc_target) * 0.618
    tp3 = calc_target

    st.markdown(f"""
    <table class="trade-table" style="width:100%">
        <tr><th>獲利點</th><th>價格</th><th>平倉比例</th><th>預期回報</th><th>操作</th></tr>
        <tr>
            <td style="color:#f5c518">TP1 (38.2%)</td>
            <td style="color:#00d4aa">${tp1:.4f}</td>
            <td>30%</td>
            <td style="color:#00d4aa">${shares_to_buy * abs(tp1-calc_entry) * 0.3:,.0f}</td>
            <td style="color:#6b7a99; font-size:0.78rem">移動止損至成本價</td>
        </tr>
        <tr>
            <td style="color:#f5c518">TP2 (61.8%)</td>
            <td style="color:#00d4aa">${tp2:.4f}</td>
            <td>40%</td>
            <td style="color:#00d4aa">${shares_to_buy * abs(tp2-calc_entry) * 0.4:,.0f}</td>
            <td style="color:#6b7a99; font-size:0.78rem">移動止損至TP1</td>
        </tr>
        <tr>
            <td style="color:#f5c518">TP3 (100%)</td>
            <td style="color:#00d4aa">${tp3:.4f}</td>
            <td>30%</td>
            <td style="color:#00d4aa">${shares_to_buy * abs(tp3-calc_entry) * 0.3:,.0f}</td>
            <td style="color:#6b7a99; font-size:0.78rem">全部平倉</td>
        </tr>
    </table>
    """, unsafe_allow_html=True)

# ─── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; margin-top:3rem; padding:1.5rem; border-top:1px solid #1e2d4a">
    <span style="color:#6b7a99; font-family:'JetBrains Mono'; font-size:0.72rem; letter-spacing:2px">
        IPA TRADING SYSTEM · 機構價格行為分析 · 基於 Mansor Sapari CMS 體系<br>
        ⚠️ 本系統僅供教育參考，不構成投資建議。交易有風險，請謹慎決策。
    </span>
</div>
""", unsafe_allow_html=True)
