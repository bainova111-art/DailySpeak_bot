"""
Telegram English Practice Bot - single-file template (aiogram 3.x)

Instructions:
1. Install dependencies:
   pip install aiogram==3.1.1

2. Set your bot token as an environment variable or paste into the TOKEN variable below.
   export TELEGRAM_BOT_TOKEN="<your token>"

3. Run: python telegram_english_bot.py

This template implements:
- /start -> main menu with 3 topics
- Topic selection -> sends a random question (as a "card")
- Inline buttons: Next question / Back to main menu
- FSM-like per-user state stored via aiogram's FSMContext (in-memory)
- Questions stored as Python lists (you can move them to JSON/db later)

"""
import os
import random
import asyncio
from typing import Optional

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, Text
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# --------------------------- CONFIG ---------------------------
TOKEN = "8525271189:AAFua-ybgQ00zlSh56Zw1okAA-lmwIgduII"
