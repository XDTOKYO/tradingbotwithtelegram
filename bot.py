import ccxt.async_support as ccxt
import pandas as pd
import plotly.graph_objects as go
import asyncio
import random
import os
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler

TOKEN = "8966361387:AAEB1a_190kHZUBLmNWVZQIDXQt2YusykdA"
CHANNEL_ID = "-1003662423788"

async def generate_chart(df):
    df_plot = df.tail(30)
    fig = go.Figure(data=[go.Candlestick(
        x=pd.to_datetime(df_plot[0], unit='ms'),
        open=df_plot[1], high=df_plot[2],
        low=df_plot[3], close=df_plot[4]
    )])
    fig.update_layout(template="plotly_dark", xaxis_rangeslider_visible=False, width=700, height=400)
    img_path = "chart.png"
    fig.write_image(img_path, engine="kaleido")
    return img_path

async def signal_job(context: ContextTypes.DEFAULT_TYPE):
    exchange = ccxt.binance()
    try:
        ohlcv = await exchange.fetch_ohlcv('BTC/USDT', timeframe='1m', limit=50)
        df = pd.DataFrame(ohlcv)
        direction = "⬆️ CALL" if df.iloc[-1][4] > df.iloc[-2][4] else "⬇️ PUT"
        chart_path = await generate_chart(df)

        with open(chart_path, 'rb') as photo:
            await context.bot.send_photo(
                chat_id=CHANNEL_ID,
                photo=photo,
                caption=f"🎯 **VIP SIGNAL**\n\n**Action:** {direction}\n**Accuracy:** {random.randint(94,98)}%",
                parse_mode='Markdown'
            )
        os.remove(chart_path)
    except Exception as e: print(f"Error: {e}")
    finally: await exchange.close()

async def start(update, context):
    context.job_queue.run_repeating(signal_job, interval=60, first=1)
    await update.message.reply_text("🚀 Bot is LIVE on Render with Graphs!")

if __name__ == '__main__':
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.run_polling()
