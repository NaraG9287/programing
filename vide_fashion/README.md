# VIBE-FASHION

Python 3.15와 Flask로 만든 데모 패션 쇼핑몰입니다. 상품은 Supabase에서 조회하며 주문은 데모이므로 실제 결제는 진행되지 않습니다.

## 실행 방법 (Windows)

프로젝트 폴더에서 다음 명령을 실행하세요.

```powershell
py -3.15 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run.py
```

설치 후 Windows에서는 프로젝트 폴더의 `run.bat`을 실행할 수 있습니다. 서버가 시작되면 브라우저에서 http://127.0.0.1:8080 을 자동으로 엽니다.

프로젝트 폴더의 `.env`에 `SUPABASE_URL`과 `SUPABASE_PUBLISHABLE_KEY`를 설정하세요. Supabase의 `products` 테이블에 대한 공개 조회 권한이 필요합니다. 상품, Bootstrap과 이미지를 불러오려면 PC가 인터넷에 연결되어 있어야 합니다.

쇼핑몰을 실행할 때는 `tests/test_shop.py`가 아니라 `run.py`를 실행하세요. 테스트 파일은 아래 테스트 명령으로 실행합니다.

`.env`의 `SECRET_KEY`는 장바구니 세션에 사용됩니다. 비워두면 실행할 때마다 임시 키가 생성되어 재시작 시 장바구니가 초기화됩니다. 운영 환경이나 여러 프로세스에서 실행할 때는 충분히 긴 무작위 키를 반드시 공통으로 설정하고 HTTPS를 사용하세요. 예를 들어 `python -c "import secrets; print(secrets.token_hex(32))"`로 키를 생성할 수 있습니다. `.env`는 Git에 올리지 마세요.

Gunicorn은 Windows를 지원하지 않으며 Linux 등 지원 환경에서 `gunicorn "app:create_app()"`으로 실행할 수 있습니다. 이 앱은 데모이므로 운영용 결제 및 주문 저장 기능은 없습니다.

## 테스트

```powershell
python -m unittest discover -s tests
```
