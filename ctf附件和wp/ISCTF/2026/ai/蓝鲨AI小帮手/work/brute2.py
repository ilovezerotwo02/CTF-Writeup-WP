# -*- coding: utf-8 -*-
"""稳健枚举：带限速重试。用法: python brute2.py <字段> <v1> <v2> ..."""
import sys, json, time
sys.path.insert(0, ".")
from chatlib import mk, chat

def make(seed=0):
    return mk()
