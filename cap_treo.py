"""Nghiệp vụ hàng chờ lên cáp treo Vinpearl có sức chứa giới hạn.

Khu chờ chứa tối đa capacity khách; khách đến trước lên cabin trước, mỗi cabin chở CABIN khách.
Hai cách cài cùng giao diện: QueueV1, QueueV2. Không dùng collections.deque.
"""
import timeit

CABIN = 6
FULL_MESSAGE = "Hàng chờ đã đầy"


class QueueV1:
    """Giải pháp 1. Hàng đợi có sức chứa capacity. enqueue khi đầy báo ValueError(FULL_MESSAGE); dequeue, peek khi rỗng
    báo IndexError("hàng đợi rỗng"); items() trả list từ đầu hàng tới cuối hàng (không làm đổi hàng đợi)."""

    def __init__(self, capacity):
        """Hàng đợi rỗng có sức chứa capacity (giữ trong thuộc tính capacity)."""
        self.capacity = capacity
        self._items = []  # đầu hàng ở vị trí 0, cuối hàng ở cuối list

    def enqueue(self, value):
        """Thêm vào cuối hàng."""
        if self.is_full():
            raise ValueError(FULL_MESSAGE)
        self._items.append(value)  # thêm ở cuối list: O(1)

    def dequeue(self):
        """Lấy đầu hàng."""
        if not self._items:
            raise IndexError("hàng đợi rỗng")
        return self._items.pop(0)  # lấy ở đầu list: dời n-1 phần tử, O(n)

    def peek(self):
        """Xem đầu hàng."""
        if not self._items:
            raise IndexError("hàng đợi rỗng")
        return self._items[0]

    def size(self):
        """Số phần tử."""
        return len(self._items)

    def is_full(self):
        """True nếu đã đủ capacity."""
        return len(self._items) >= self.capacity

    def items(self):
        """List từ đầu tới cuối hàng."""
        return list(self._items)  # trả bản sao để bên ngoài không làm đổi hàng đợi


class QueueV2:
    """Giải pháp 2: cùng giao diện, cùng kết quả, cách làm khác, mọi thao tác trừ items() là O(1): khu chờ 100.000 chỗ,
    200.000 lượt thêm và 200.000 lượt lấy trong 1 giây. Chỉ tạo list lưu trữ một lần trong __init__; sau đó không append,
    pop, insert, del, cắt lát trên list đó."""

    def __init__(self, capacity):
        """Hàng đợi rỗng có sức chứa capacity (giữ trong thuộc tính capacity)."""
        self.capacity = capacity
        self._data = [None] * capacity  # vùng lưu trữ cố định, tạo đúng một lần
        self._head = 0  # vị trí đầu hàng trong _data
        self._count = 0  # số phần tử đang chờ

    def enqueue(self, value):
        """Thêm vào cuối hàng."""
        if self._count == self.capacity:
            raise ValueError(FULL_MESSAGE)
        # ô trống đầu tiên sau cuối hàng, quay vòng bằng phép chia lấy dư
        self._data[(self._head + self._count) % self.capacity] = value
        self._count += 1

    def dequeue(self):
        """Lấy đầu hàng."""
        if self._count == 0:
            raise IndexError("hàng đợi rỗng")
        value = self._data[self._head]
        self._data[self._head] = None  # nhả tham chiếu, không dời phần tử nào
        self._head = (self._head + 1) % self.capacity
        self._count -= 1
        return value

    def peek(self):
        """Xem đầu hàng."""
        if self._count == 0:
            raise IndexError("hàng đợi rỗng")
        return self._data[self._head]

    def size(self):
        """Số phần tử."""
        return self._count

    def is_full(self):
        """True nếu đã đủ capacity."""
        return self._count == self.capacity

    def items(self):
        """List từ đầu tới cuối hàng."""
        return [self._data[(self._head + k) % self.capacity] for k in range(self._count)]


class Station:
    """Có sẵn. Ga cáp treo: hàng chờ queue và số vé đã cấp."""

    def __init__(self, queue):
        self.queue = queue
        self.issued = 0


def join(station, n_text):
    """n khách (1 đến 10) cùng xếp hàng, cấp vé "CT" + 4 chữ số. Sai báo ValueError("Số khách phải từ 1 đến 10");
    không đủ chỗ cho cả nhóm báo ValueError("Hàng chờ chỉ còn <r> chỗ") và không thêm ai. Trả về list vé."""
    text = n_text.strip() if isinstance(n_text, str) else ""
    if not text.isdigit() or not 1 <= int(text) <= 10:
        raise ValueError("Số khách phải từ 1 đến 10")
    n = int(text)
    queue = station.queue
    remaining = queue.capacity - queue.size()
    if n > remaining:  # cả nhóm không vừa thì không ai được thêm
        raise ValueError(f"Hàng chờ chỉ còn {remaining} chỗ")
    tickets = []
    for _ in range(n):
        station.issued += 1
        ticket = "CT%04d" % station.issued
        queue.enqueue(ticket)
        tickets.append(ticket)
    return tickets


def board(station):
    """Một cabin rời ga: lấy tối đa CABIN khách đầu hàng, trả về list vé. Hàng trống báo ValueError("Không có khách đang chờ")."""
    queue = station.queue
    if queue.size() == 0:
        raise ValueError("Không có khách đang chờ")
    count = min(CABIN, queue.size())
    return [queue.dequeue() for _ in range(count)]


def switch(station, cls):
    """Chuyển ga sang hàng chờ lớp cls (cùng capacity), giữ nguyên khách và thứ tự. Trả về hàng chờ mới."""
    new_queue = cls(station.queue.capacity)
    for ticket in station.queue.items():  # items() đã theo thứ tự từ đầu hàng
        new_queue.enqueue(ticket)
    station.queue = new_queue
    return new_queue


def make_station(cls=QueueV1):
    """Có sẵn. Ga mẫu: sức chứa 12, đã có 8 khách."""
    station = Station(cls(12))
    join(station, "5")
    join(station, "3")
    return station


def workload(cls, n):
    """Có sẵn. Hàng chờ n chỗ: thêm đầy, lấy hết, làm hai vòng."""
    queue = cls(n)
    for _ in range(2):
        for k in range(n):
            queue.enqueue(k)
        while queue.size() > 0:
            queue.dequeue()


def benchmark(sizes):
    """Với từng n: đo (ms) workload trên QueueV1 và QueueV2. Trả về list bộ (n, ms 1, ms 2)."""
    rows = []
    for n in sizes:
        ms_1 = timeit.timeit(lambda: workload(QueueV1, n), number=1) * 1000
        ms_2 = timeit.timeit(lambda: workload(QueueV2, n), number=1) * 1000
        rows.append((n, ms_1, ms_2))
    return rows
