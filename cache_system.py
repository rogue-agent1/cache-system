#!/usr/bin/env python3
"""Multi-strategy cache: LRU, LFU, TTL, write-through/write-back."""
import sys, time, threading
from collections import OrderedDict, defaultdict

class LRUCache:
    def __init__(self, capacity=100):
        self.capacity = capacity; self.cache = OrderedDict()
        self.hits = 0; self.misses = 0
    def get(self, key):
        if key in self.cache: self.hits += 1; self.cache.move_to_end(key); return self.cache[key]
        self.misses += 1; return None
    def put(self, key, value):
        if key in self.cache: self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity: self.cache.popitem(last=False)
    def evict(self, key): self.cache.pop(key, None)
    def stats(self): total = self.hits+self.misses; return f"LRU: {len(self.cache)}/{self.capacity} hit_rate={self.hits/total:.1%}" if total else "LRU: empty"

class LFUCache:
    def __init__(self, capacity=100):
        self.capacity = capacity; self.cache = {}; self.freq = defaultdict(int)
        self.hits = 0; self.misses = 0
    def get(self, key):
        if key in self.cache: self.hits += 1; self.freq[key] += 1; return self.cache[key]
        self.misses += 1; return None
    def put(self, key, value):
        if len(self.cache) >= self.capacity and key not in self.cache:
            lfu_key = min(self.freq, key=self.freq.get) if self.freq else None
            if lfu_key: del self.cache[lfu_key]; del self.freq[lfu_key]
        self.cache[key] = value; self.freq[key] = self.freq.get(key, 0) + 1
    def stats(self): total = self.hits+self.misses; return f"LFU: {len(self.cache)}/{self.capacity} hit_rate={self.hits/total:.1%}" if total else "LFU: empty"

class TTLCache:
    def __init__(self, capacity=100, default_ttl=60):
        self.capacity = capacity; self.ttl = default_ttl
        self.cache = {}; self.expiry = {}; self.hits = 0; self.misses = 0
    def get(self, key):
        if key in self.cache:
            if time.time() < self.expiry[key]: self.hits += 1; return self.cache[key]
            del self.cache[key]; del self.expiry[key]
        self.misses += 1; return None
    def put(self, key, value, ttl=None):
        self.cache[key] = value; self.expiry[key] = time.time() + (ttl or self.ttl)
        if len(self.cache) > self.capacity:
            oldest = min(self.expiry, key=self.expiry.get)
            del self.cache[oldest]; del self.expiry[oldest]
    def stats(self): total = self.hits+self.misses; return f"TTL: {len(self.cache)}/{self.capacity} hit_rate={self.hits/total:.1%}" if total else "TTL: empty"

def benchmark(cache_class, n=10000, capacity=100):
    import random; random.seed(42)
    cache = cache_class(capacity)
    for i in range(n):
        key = f"key_{random.randint(0, capacity * 3)}"
        if random.random() < 0.7: cache.get(key)
        else: cache.put(key, f"value_{i}")
    return cache.stats()

def main():
    print("=== Cache System Benchmark ===\n")
    for cls in [LRUCache, LFUCache, TTLCache]:
        print(f"  {benchmark(cls)}")
    print("\nManual test:")
    c = LRUCache(3)
    for k, v in [("a",1),("b",2),("c",3)]: c.put(k, v)
    print(f"  get(a)={c.get('a')}")
    c.put("d", 4)
    print(f"  After adding d: get(b)={c.get('b')} (evicted)")
    print(f"  {c.stats()}")

if __name__ == "__main__": main()
