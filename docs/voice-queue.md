# 통화 대기열과 3자 통화

서버에 대기열 API가 배포된 뒤 사용합니다. KAT_API_KEY와 KAT_ACCOUNT_ID를 환경에 지정하고 설치된 SDK에서 python examples/voice_queue.py를 실행하면 대기열과 진행 중인 회의의 첫 페이지를 조회합니다. 아래 코드는 설정을 변경하거나 초대 전화를 걸 수 있습니다.

```python
from koreaaitel import KAT

kat = KAT()

def create_line(number, agent_id):
    return kat.queues.create(number=number, friendly_name="sales", max_size=10,
                             max_wait_seconds=120, agent_ids=[agent_id])

def ready(agent_id, version):
    return kat.queues.set_availability(agent_id, state="ready", version=version)

def add_agent(call_id, agent_id, recording_consent, operation_key):
    if recording_consent is not True:
        raise ValueError("참여자 동의 확인 필요")
    room = kat.conferences.promote(call_id, recording_consent=True,
                                  idempotency_key=operation_key + "-promote")
    invite = kat.conferences.invite(room.conference_id, agent_id=agent_id,
                                   idempotency_key=operation_key + "-invite")
    return kat.conferences.operation(invite.operation_id)
```

AsyncKAT에서는 동일한 메서드를 await로 호출합니다. 수신 VoiceML에서 `<Response><Enqueue>sales</Enqueue></Response>`를 반환합니다. 상담원 최초 버전은 0입니다. 준비 상태를 60초 이내에 갱신하고 충돌 시 queues.availability로 최신 버전을 읽습니다. 수동 호출에는 `<Dial><Queue>sales</Queue></Dial>`을 사용합니다.

기존 2인 통화를 승격하면 원 참여자 중 한 명이 나갈 때 회의가 끝납니다. 같은 요청의 재시도에는 같은 operation_key를 사용하세요. 초대 접수 후 operation 상태와 participants 목록으로 참여를 확인합니다. update_participant의 hold와 muted는 독립적입니다. 대기자 이동은 queues.move에 대기열 ID, 통화 ID 또는 Front, url과 idempotency_key를 전달합니다.
