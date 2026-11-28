
## Step B: Pod에 주입 (config-pod)
- Pod: Running 1/1 (wait로 Ready 확인 후 exec)
- env: LOG_LEVEL=info, MODEL_NAME=dummy-model-v1 (예측 일치: 키가 환경 변수 이름)
- /etc/config: LOG_LEVEL, MODEL_NAME는 심볼릭 링크(LOG_LEVEL -> ..data/LOG_LEVEL), ..data -> ..2026_11_28_13_43_25... 폴더 (예측과 다른 점: 평범한 파일이 아님)
- 파일 이름 = 키 이름 (예측 일치)
- cat /etc/config/LOG_LEVEL 결과: 이번 출력에는 없음 (Step C 루프에서 확인)
- 가설(미검증): 값이 바뀔 때 새 시각 폴더를 만들고 ..data 링크만 교체하는 구조
