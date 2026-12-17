"""KAT_API_KEY와 KAT_ACCOUNT_ID 설정 후 실행합니다. 조회만 수행합니다."""

from koreaaitel import KAT


def main() -> None:
    client = KAT()
    for q in client.queues.list().queues:
        print(q.friendly_name, q.current_size, q.average_wait_time)
    for room in client.conferences.list(status="in-progress").conferences:
        print(room.conference_id, room.participant_count)


if __name__ == "__main__":
    main()
