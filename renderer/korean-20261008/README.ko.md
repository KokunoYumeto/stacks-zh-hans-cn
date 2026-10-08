# Stacks Project 한국어 웹판과 편집 가능한 소스

이 묶음은 2026년 10월 8일 공개된 한국어 수정본을 반영한 웹판입니다. 제53장 「대수곡선」과 제59장 「에탈 코호몰로지」를 해당 공개본의 LaTeX에서 다시 생성했습니다. 나머지 114장의 웹 본문은 기존 공개본과 동일합니다. 모든 장의 다운로드 링크와 검토 안내는 현재 판본으로 연결됩니다.

공식 영어 원문은 Stacks Project 커밋 `a04446e57ec1fbc252a871afcec7752fb2807b14`입니다. 공식 원문의 오류 제안과 독립적인 수학적 추가 내용은 번역 본문과 구분합니다. 이번 작업은 두 장의 한정된 교정 반영이며, 전체 번역을 새로 검토했다거나 인간 전문가가 검토했다는 뜻은 아닙니다.

## 읽기와 다운로드

1. [현재 누적 PDF](https://github.com/KokunoYumeto/stacks-ko-kr/releases/download/ko-kr-2026.10.08-source-fidelity-r1/00_Stacks_Project_ko-KR_Cumulative_116_Chapters.pdf)
2. [직접 내려받는 누적 LaTeX](https://github.com/KokunoYumeto/stacks-ko-kr/releases/download/ko-kr-2026.10.08-source-fidelity-r1/01_Stacks_Project_ko-KR_Cumulative_116_Chapters.tex)
3. [PDF의 전체 편집 가능한 소스 ZIP](https://github.com/KokunoYumeto/stacks-ko-kr/releases/download/ko-kr-2026.10.08-source-fidelity-r1/02_Stacks_Project_ko-KR_Complete_116_Chapter_Source.zip)
4. [웹에서 읽기](https://kokunoyumeto.github.io/stacks-zh-hans-cn/ko/index.html)
5. [수정 이유와 전문가 검토 기록](https://github.com/KokunoYumeto/stacks-ko-kr/blob/c1f8c18618052cdffaa84837f379c900f8129a63/editions/2026-10-08-source-fidelity/review/README.ko.md)
6. [Zenodo 영구 보존본](https://zenodo.org/records/23233972)

## 묶음의 구성

- `site/ko`: 현재 웹판의 118개 HTML 파일과 공통 화면 구성 파일입니다.
- `edition`: 정확한 공개 LaTeX 소스 묶음의 모든 파일과 공개 검증 기록입니다. PDF 재현 방법은 이 디렉터리의 한국어 안내에 있습니다.
- `baseline`: 수정 전 한국어 웹판, 변환기의 고정 입력, 공통 변환기입니다. 수학 내용과 이전 선택을 확인하거나 두 장의 변경을 재현할 수 있도록 보존합니다.
- `update_ko_reader_20261008.py`: 두 장의 재생성, 나머지 본문의 보존, 링크 갱신 및 수식·식별자 검사를 수행하는 코드입니다.
- `BUILD_VALIDATION.json`: 원문 파일의 해시, 114개 본문의 보존, 수식과 참조 검사 결과입니다.
- `CONTENTS.json`: 각 파일의 바이트 수와 SHA-256입니다.

Python 3.11 이상과 Pandoc이 설치된 환경에서 묶음의 최상위 디렉터리에서 다음 명령을 실행하십시오.

```text
python update_ko_reader_20261008.py --repo baseline --edition edition --out regenerated
```

`regenerated/ko`의 HTML은 `site/ko`에 들어 있는 같은 이름의 파일과 일치해야 합니다. `site/assets`를 함께 배치하면 화면 구성이 유지됩니다. 다른 언어로 이동하는 링크는 공개 다국어 웹사이트의 배치 구조를 전제로 합니다.

수식은 MathJax 3.2.2, 도표는 XyJax-v3 3.0.1을 사용하며 jsDelivr에서 불러오므로 네트워크 연결이 필요합니다. 복잡한 도표의 표시 및 접근성에는 한계가 있습니다. PDF와 LaTeX를 함께 확인할 수 있습니다. 수식의 변환 전후 일치와 일부 화면 검사는 모든 번역 선택이나 모든 브라우저 표시의 정확성을 보증하지 않습니다.

## 출처와 제작

초기 번역: OpenAI Codex — GPT-5.6 Sol, Ultra effort. 이번 공개본의 한정된 교정 통합 및 웹판 갱신: OpenAI Codex — GPT-6 Astra, Ultra effort. 개별 수정의 출처와 이전 기록은 검토 자료에 구분하여 보존했습니다. 인간 전문가의 검토와 제안은 환영하지만, 기존 검토가 있었다고 주장하지 않습니다.

원문의 GFDL 1.2 또는 그 이후 버전 조건을 유지합니다. 전체 라이선스와 원래 출처 표시는 `edition`의 소스에 포함되어 있습니다. 공식 Stacks Project의 승인이나 보증을 뜻하지 않습니다.
