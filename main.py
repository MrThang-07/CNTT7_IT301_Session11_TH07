"""Chương trình menu dòng lệnh hàng chờ cáp treo Vinpearl. Chạy: python main.py"""
from cap_treo import QueueV1, QueueV2, make_station, join, board, switch, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINPEARL - CÁP TREO =====")
    print("1. Xem hàng chờ")
    print("2. Khách xếp hàng")
    print("3. Cabin rời ga")
    print("4. Chọn giải pháp hàng chờ")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def view_queue(station):
    """In các vé đang chờ và số khách / sức chứa."""
    queue = station.queue
    tickets = queue.items()
    print(", ".join(tickets) if tickets else "(không có khách)")
    note = " (đầy)" if queue.is_full() else ""
    print(f"Đang chờ {queue.size()}/{queue.capacity} khách{note}")


def choose_solution(station):
    """Menu phụ chọn giải pháp; giữ nguyên khách và thứ tự."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    choice = input("Chọn giải pháp: ").strip()
    if choice == "1":
        queue = switch(station, QueueV1)
    elif choice == "2":
        queue = switch(station, QueueV2)
    else:
        print("Lựa chọn không hợp lệ.")
        return
    print(f"Đang dùng giải pháp {choice}, giữ {queue.size()} khách.")


def run_benchmark():
    """In bảng đo thời gian (ms) của hai giải pháp."""
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for n, ms_1, ms_2 in benchmark(SIZES):
        print(f"{n} | {ms_1:.1f} | {ms_2:.1f}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    station = make_station(QueueV1)  # ga mẫu: sức chứa 12, đã có 8 khách

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
        except EOFError:  # hết dữ liệu nhập thì thoát an toàn
            print("Cáp treo dừng hoạt động. Tạm biệt!")
            break

        try:
            if choice == "1":
                view_queue(station)
            elif choice == "2":
                tickets = join(station, input("Số khách: "))
                if len(tickets) == 1:
                    print(f"Đã cấp vé {tickets[0]}.")
                else:
                    print(f"Đã cấp vé {tickets[0]} đến {tickets[-1]}.")
            elif choice == "3":
                tickets = board(station)
                print("Cabin chở: " + ", ".join(tickets))
            elif choice == "4":
                choose_solution(station)
            elif choice == "5":
                run_benchmark()
            elif choice == "6":
                print("Cáp treo dừng hoạt động. Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except EOFError:
            print("Cáp treo dừng hoạt động. Tạm biệt!")
            break


if __name__ == "__main__":
    main()
