import random
import time

class Node:
    def __init__(self, key, value):
        self.data = (key, value)
        self.next = None
        self.prev = None

class DoublyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None

    def push(self, key, value):
        new_node = Node(key, value)
        new_node.next = self.head
        if self.head:
            self.head.prev = new_node
        else:
            self.tail = new_node
        self.head = new_node
        return new_node

    def remove(self, node):
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        node.prev = None
        node.next = None

    def move_to_front(self, node):
        if node != self.head:
            self.remove(node)
            node.next = self.head
            if self.head:
                self.head.prev = node
            else:
                self.tail = node
            self.head = node

    def remove_last(self):
        if self.tail:
            last = self.tail
            self.remove(last)
            return last
        return None

class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.cache = {}          # key -> Node
        self.list = DoublyLinkedList()

    def get(self, key):
        if key in self.cache:
            node = self.cache[key]
            self.list.move_to_front(node)
            return node.data[1]
        return -1

    def put(self, key, value):
        if key in self.cache:
            node = self.cache[key]
            node.data = (key, value)
            self.list.move_to_front(node)
        else:
            if len(self.cache) >= self.capacity:
                last = self.list.remove_last()
                if last:
                    del self.cache[last.data[0]]
            new_node = self.list.push(key, value)
            self.cache[key] = new_node

def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n//2), random.randint(n//2, n-1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:        # ~3% Update
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:                                 # ~97% Range
            if random.random() < p_hot:       # 95% «гарячих» діапазонів
                left, right = random.choice(hot)
            else:                             # 5% випадкових
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries


def range_sum_no_cache(array, left, right):
    # Проста сума без кешування
    return sum(array[left:right+1])

def update_no_cache(array, index, value):
    array[index] = value

CACHE_CAPACITY = 1000

def range_sum_with_cache(array, left, right, cache: LRUCache):
    key = (left, right)
    cached = cache.get(key)
    if cached != -1:
        return cached
    s = sum(array[left:right+1])
    cache.put(key, s)
    return s

def update_with_cache(array, index, value, cache: LRUCache):
    array[index] = value
    keys = list(cache.cache.keys())
    for key in keys:
        L, R = key
        if L <= index <= R:
            node = cache.cache.get(key)
            if node:
                cache.list.remove(node) 
                del cache.cache[key] 

def run_without_cache(arr, queries):
    a = arr[:]  
    start = time.perf_counter()
    total = 0  
    for q in queries:
        if q[0] == "Range":
            _, L, R = q
            total ^= range_sum_no_cache(a, L, R)  
        else:
            _, idx, val = q
            update_no_cache(a, idx, val)
    elapsed = time.perf_counter() - start
    return elapsed, total 

def run_with_cache(arr, queries):
    a = arr[:]  # копія
    cache = LRUCache(CACHE_CAPACITY)
    start = time.perf_counter()
    total = 0
    for q in queries:
        if q[0] == "Range":
            _, L, R = q
            total ^= range_sum_with_cache(a, L, R, cache)
        else:
            _, idx, val = q
            update_with_cache(a, idx, val, cache)
    elapsed = time.perf_counter() - start
    return elapsed, total

def main():
    random.seed(42) 
    n = 100_000
    q = 50_000

    array = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q)

    t_no, chk_no = run_without_cache(array, queries)

    t_lru, chk_lru = run_with_cache(array, queries)

    speedup = (t_no / t_lru) if t_lru > 0 else float('inf')
    print(f"Без кешу : {t_no:7.2f} c")
    print(f"LRU-кеш  : {t_lru:7.2f} c  (прискорення ×{speedup:0.2f})")

if __name__ == "__main__":
    main()