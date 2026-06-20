# ==============================================================================
# MOTOR FRACTAL - MODELO DE TRIÁNGULOS (DEFINITIVO)
# Autor: Edi Salvador Chávez Santamaría (2026)
# Descripción: Invariante Fractal 'Ángulo Theta' y Entropía de Hugo (S_H)
# ==============================================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import time
from alpaca.data.historical import CryptoHistoricalDataClient
from alpaca.data.requests import CryptoBarsRequest
from alpaca.data.timeframe import TimeFrame

# --- CONFIGURACIÓN DE SEGURIDAD ---
# ¡IMPORTANTE! Sustituye estos valores con tus propias llaves antes de ejecutar
ALPACA_API_KEY = "TU_API_KEY_AQUI"
ALPACA_SECRET_KEY = "TU_SECRET_KEY_AQUI"

class HugoFractalEngine:
    def __init__(self, delta_t_seconds=60):
        self.delta_t = delta_t_seconds

    def compute_hugo_metrics(self, df):
        data = df.copy()
        data['R'] = data['close'].pct_change()
        data['Magnitude'] = data['R'].abs().replace(0, 1e-8)
        
        # Ecuaciones fundamentales
        data['Theta'] = np.arctan(np.log(data['Magnitude'] / self.delta_t))
        data['Epsilon'] = (np.pi / 2) - data['Theta']
        data['d_i'] = np.abs(data['Theta'] + data['Epsilon'] - (np.pi / 2)) / np.sqrt(2)
        
        return data.dropna()

    def calculate_hugo_entropy(self, df_metrics, window=252):
        d_i_squared = df_metrics['d_i'] ** 2
        return np.sqrt(d_i_squared.rolling(window=window).mean())

    def classify_market_condition(self, s_h):
        if pd.isna(s_h): return "NEUTRAL"
        if s_h < 0.05: return "RENTABLE"
        elif 0.05 <= s_h <= 0.15: return "NEUTRAL"
        else: return "NO RENTABLE"

# --- EJECUCIÓN PRINCIPAL ---
client = CryptoHistoricalDataClient(api_key=ALPACA_API_KEY, secret_key=ALPACA_SECRET_KEY)
engine = HugoFractalEngine(delta_t_seconds=60)
ACTIVO = "BTC/USD"

print(f"🛰️ Conectando pipeline fractal para {ACTIVO}...")

try:
    while True:
        request_params = CryptoBarsRequest(symbol_or_symbols=[ACTIVO], timeframe=TimeFrame.Minute, limit=300)
        bars = client.get_crypto_bars(request_params)
        df_crudo = bars.df.reset_index(level=0, drop=True)[['close']]
        
        df_metrics = engine.compute_hugo_metrics(df_crudo)
        df_metrics['S_H'] = engine.calculate_hugo_entropy(df_metrics, window=50)
        
        ultimo = df_metrics.iloc[-1]
        condicion = engine.classify_market_condition(ultimo['S_H'])
        
        print(f"[{time.strftime('%H:%M:%S')}] Precio: ${ultimo['close']:.2f} | S_H: {ultimo['S_H']:.4f} | CONDICIÓN: {condicion}")
        
        time.sleep(62) # Sincronización básica de barra
except KeyboardInterrupt:
    print("\n🛑 Monitoreo detenido.")
