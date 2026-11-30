"""연플랜 발표 데모 영상(초안) 녹화 — npx vite preview --port 4173 를 먼저 띄운 뒤 실행
페르소나: 김연세 — 경제학과 3학년, 이번 학기 심리학 복수전공 신청.
화면 왼쪽에 장면 설명, 오른쪽에 페르소나 카드, 가운데 휴대폰 화면. 누르는 곳에는 동그라미 표시.
사용: python3 record.py [BASE_URL] [OUT_DIR]
"""
import asyncio, json, sys, os
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:4173/YonPlan/'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/demo/out'
W, H = 1920, 1080

OVERLAY = r"""
(() => {
  const css = `
  #dm-cap{position:fixed;left:70px;top:50%;transform:translateY(-50%);width:560px;font-family:'Noto Sans KR',sans-serif;color:#111827;z-index:99999;pointer-events:none}
  #dm-cap .n{display:inline-block;background:#254BB9;color:#fff;font-weight:800;font-size:22px;border-radius:999px;padding:6px 18px;margin-bottom:18px}
  #dm-cap .t{font-size:40px;line-height:54px;font-weight:800;letter-spacing:-.5px;margin-bottom:18px}
  #dm-cap .b{font-size:24px;line-height:38px;color:#4B5568;font-weight:500}
  #dm-cap .b b{color:#254BB9}
  #dm-cap{transition:opacity .35s} #dm-cap.hide{opacity:0}
  #dm-side{position:fixed;right:70px;top:50%;transform:translateY(-50%);width:460px;font-family:'Noto Sans KR',sans-serif;z-index:99999;pointer-events:none;background:#fff;border-radius:28px;box-shadow:0 10px 40px rgba(32,52,109,.12);padding:30px 32px}
  #dm-side .h{font-size:15px;font-weight:800;color:#254BB9;letter-spacing:.5px;margin-bottom:10px}
  #dm-side .nm{font-size:30px;font-weight:800;color:#111827}
  #dm-side .sub{font-size:18px;color:#4B5568;margin:6px 0 18px;line-height:28px}
  #dm-side .q{font-size:18px;font-weight:700;color:#111827;margin-bottom:10px}
  #dm-side li{font-size:18px;line-height:28px;color:#9aa0ab;margin:0 0 10px;list-style:none;padding-left:30px;position:relative}
  #dm-side li::before{content:'';position:absolute;left:0;top:5px;width:18px;height:18px;border-radius:50%;border:2px solid #c9cfdb}
  #dm-side li.on{color:#111827;font-weight:700}
  #dm-side li.on::before{border-color:#254BB9;background:#254BB9}
  #dm-side li.done{color:#4B5568}
  #dm-side li.done::before{border-color:#254BB9;background:#fff;content:'✓';font-size:13px;line-height:15px;text-align:center;color:#254BB9;font-weight:800}
  .dm-tap{position:fixed;width:56px;height:56px;margin:-28px 0 0 -28px;border-radius:50%;background:rgba(37,75,185,.35);border:3px solid #254BB9;z-index:100000;pointer-events:none;animation:dmTap .7s ease-out forwards}
  @keyframes dmTap{0%{transform:scale(.4);opacity:1}40%{transform:scale(.85);opacity:1}100%{transform:scale(1.6);opacity:0}}
  #dm-card{position:fixed;inset:0;background:#fff;z-index:100001;display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:'Noto Sans KR',sans-serif;transition:opacity .5s}
  #dm-card.hide{opacity:0;pointer-events:none}
  #dm-card .k{font-size:24px;font-weight:800;color:#254BB9;margin-bottom:22px;letter-spacing:1px}
  #dm-card .t{font-size:56px;font-weight:800;color:#111827;text-align:center;line-height:76px;letter-spacing:-1px}
  #dm-card .s{font-size:26px;color:#4B5568;margin-top:26px;text-align:center;line-height:42px}
  .demo-bar{display:none!important}
  #phone{zoom:1.17}
  `;
  const add = () => {
    if (document.getElementById('dm-style')) return;
    const st = document.createElement('style'); st.id = 'dm-style'; st.textContent = css; document.head.appendChild(st);
    const cap = document.createElement('div'); cap.id = 'dm-cap'; document.body.appendChild(cap);
    const side = document.createElement('div'); side.id = 'dm-side'; document.body.appendChild(side);
  };
  window.__cap = (n, t, b) => { add(); const c = document.getElementById('dm-cap'); c.classList.add('hide');
    setTimeout(() => { c.innerHTML = (n ? `<div class="n">${n}</div>` : '') + `<div class="t">${t}</div><div class="b">${b}</div>`; c.classList.remove('hide'); }, 250); };
  window.__side = (cur) => { add(); const qs = ['복수전공을 하면 경제학 졸업요건은 어떻게 바뀌나요?', '이미 들은 심리학 과목도 인정되나요?', '아직 안 들은 필수 과목은 무엇인가요?', '남은 학기에 언제 들을지 정해 둘 수 있나요?'];
    document.getElementById('dm-side').innerHTML = `<div class="h">PERSONA</div><div class="nm">김연세 (22)</div><div class="sub">경제학과 3학년 2학기<br>이번 학기 심리학 복수전공 신청<br>2028년 2월 졸업 예정</div><div class="q">궁금한 것</div><ul style="margin:0;padding:0">${qs.map((q, i) => `<li class="${i === cur ? 'on' : i < cur ? 'done' : ''}">${q}</li>`).join('')}</ul>`; };
  window.__tap = (x, y) => { const d = document.createElement('div'); d.className = 'dm-tap'; d.style.left = x + 'px'; d.style.top = y + 'px'; document.body.appendChild(d); setTimeout(() => d.remove(), 800); };
  window.__card = (k, t, s) => { add(); let c = document.getElementById('dm-card'); if (!c) { c = document.createElement('div'); c.id = 'dm-card'; document.body.appendChild(c); }
    c.innerHTML = `<div class="k">${k}</div><div class="t">${t}</div><div class="s">${s}</div>`; c.classList.remove('hide'); };
  window.__cardHide = () => { const c = document.getElementById('dm-card'); if (c) c.classList.add('hide'); };
})();
"""


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        # 1) 준비: 예시 데이터에서 복수전공만 뺀 '신청 전' 상태를 저장
        prep = await b.new_context(viewport={'width': W, 'height': H})
        pg = await prep.new_page()
        await pg.goto(BASE); await pg.wait_for_timeout(600)
        await pg.evaluate("localStorage.setItem('yonplan.v1.tour','1')")
        await pg.reload(); await pg.wait_for_timeout(500)
        await pg.click('[data-act=demo]'); await pg.wait_for_timeout(600)
        await pg.evaluate("""() => { const k='yonplan.v4.demo'; const d=JSON.parse(localStorage.getItem(k)); d.profile.tracks=[]; d.plan=d.plan.filter(x=>x.c!=='PSY2104'); localStorage.setItem(k, JSON.stringify(d)); }""")
        state = await prep.storage_state(); await prep.close()

        # 2) 녹화
        ctx = await b.new_context(viewport={'width': W, 'height': H}, storage_state=state,
                                  record_video_dir=OUT, record_video_size={'width': W, 'height': H})
        await ctx.add_init_script(OVERLAY)
        pg = await ctx.new_page()
        await pg.goto(BASE); await pg.wait_for_timeout(300)

        async def cap(n, t, body, side=None):
            await pg.evaluate("([n,t,b]) => window.__cap(n,t,b)", [n, t, body])
            if side is not None: await pg.evaluate("(i) => window.__side(i)", side)

        async def tap(loc, wait=900):
            await loc.scroll_into_view_if_needed()
            bb = await loc.bounding_box()
            x, y = bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
            await pg.mouse.move(x, y, steps=12)
            await pg.evaluate("([x,y]) => window.__tap(x,y)", [x, y])
            await pg.wait_for_timeout(250)
            await loc.click()
            await pg.wait_for_timeout(wait)

        async def scroll_to(loc, wait=700):
            await loc.evaluate("e => { const sc = e.closest('.scroll'); const a = sc.getBoundingClientRect(), r = e.getBoundingClientRect(); sc.scrollTo({ top: sc.scrollTop + r.top - a.top - 90, behavior: 'smooth' }); }")
            await pg.wait_for_timeout(wait)

        scr = lambda sel: pg.locator('#screen ' + sel)

        # 장면 0: 표지
        await pg.evaluate("() => window.__card('YON-PLAN DEMO', '복수전공을 신청한 학생은<br>무엇을 더 들어야 할까?', '경제학과 3학년 김연세 학생이 이번 학기 심리학 복수전공을 신청했습니다.<br>연플랜으로 바뀐 졸업요건을 확인해 봅니다.')")
        await pg.wait_for_timeout(5200)
        await pg.evaluate("() => window.__cardHide()")
        await cap('1', '지금 내 졸업 현황', '들은 과목을 등록해 두면, 연세포탈처럼 <b>이미 이수한 과목</b>을 기준으로 졸업까지 남은 학점을 계산합니다.<br><br>지금은 <b>경제학 단일전공</b> 기준입니다.', 0)
        await pg.wait_for_timeout(4200)
        await tap(scr('.f-req .f-more'), 1200)
        await cap('1', '복수전공 신청 전', '경제학 전공은 <b>48학점 중 24학점</b>을 들었고,<br>그중 전공선택이 <b>21학점</b> 남았습니다.')
        await scroll_to(scr('.gh').first, 3600)

        # 장면 2: 복수전공 반영
        await cap('2', '복수전공 신청을 학적에 반영', '내 정보의 <b>정보 수정</b>에서 추가 이수과정으로<br><b>복수전공 · 심리학</b>을 고릅니다.<br><br>부전공·연계전공·마이크로전공도 함께 고를 수 있습니다.', 0)
        await tap(pg.locator('#tabs [data-tab="me"]'), 900)
        await tap(scr('.f-me-edit'), 900)
        await scroll_to(scr('.track-chips'), 600)
        await tap(scr('[data-act="trackToggle"][data-t="복수전공"]'), 700)
        sel = scr('select[data-tdept="0"]')
        await sel.scroll_into_view_if_needed()
        bb = await sel.bounding_box(); await pg.evaluate("([x,y]) => window.__tap(x,y)", [bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2])
        await pg.wait_for_timeout(300); await sel.select_option('심리학'); await pg.wait_for_timeout(900)
        await tap(scr('[data-act="setupNext"]'), 1300)

        # 장면 3: 바뀐 졸업요건
        await cap('3', '바뀐 졸업요건', '경제학 전공 요구 학점이 <b>48 → 36학점</b>으로 줄고,<br><b>심리학(2전공) 36학점</b>이 새로 생겼습니다.', 1)
        await tap(pg.locator('#tabs [data-tab="home"]'), 900)
        await pg.wait_for_timeout(2600)
        await tap(scr('.f-req .f-more'), 1200)
        await scroll_to(scr('.gh').nth(0), 3200)
        await cap('3', '이미 들은 과목도 인정', '복수전공 신청 전에 들었던 심리학 과목 <b>18학점</b>이<br>심리학(2전공) 요건에 자동으로 들어갔습니다.', 1)
        await scroll_to(scr('.gh').nth(1), 2600)
        psy_sel = scr('.gh').nth(1).locator('xpath=following-sibling::*[1]').locator('.li', has_text='전공선택').first
        await tap(psy_sel, 1200)
        await cap('3', '어떤 과목이 인정됐는지', '영역을 누르면 <b>인정된 과목</b>과 남은 학점을 확인할 수 있습니다.', 1)
        await pg.wait_for_timeout(3600)

        # 장면 4: 놓치기 쉬운 항목
        await cap('4', '놓치기 쉬운 필수 과목', '아직 듣지 않은 필수 과목을 모아 알려 줍니다.<br><br>심리학 전공필수 <b>심리학의실험연구방법</b>을 아직 듣지 않았습니다.', 2)
        await tap(pg.locator('#tabs [data-tab="home"]'), 900)
        await scroll_to(scr('.f-miss'), 4200)

        # 장면 5: 로드맵에 계획
        await cap('5', '남은 학기에 계획 담기', '로드맵에서 다음 학기(4학년 1학기)에<br><b>+ 과목 추가</b>로 이 과목을 담습니다.', 3)
        await tap(pg.locator('#tabs [data-tab="roadmap"]'), 900)
        add = scr('#sem-2027-1 .f-add')
        await scroll_to(add, 900)
        await tap(add, 1000)
        await tap(scr('[data-act="addF"]', ).filter(has_text='심리'), 800)
        must = scr('.chips.sub button', ).filter(has_text='전공필수')
        if await must.count(): await tap(must.first, 900)
        opt = scr('.opt-wrap').filter(has_text='심리학의실험연구방법').first
        info = opt.locator('[data-act="courseInfo"]')
        if await info.count():
            await cap('5', '과목 정보 확인', '<b>ⓘ</b>를 누르면 수업 방식, 평가, 선수과목을 볼 수 있습니다.<br>선수과목 심리학개론은 이미 이수했습니다.', 3)
            await tap(info.first, 3600)
            await tap(pg.locator('.sheet [data-act="closeSheet"]').last, 800)
        await tap(opt.locator('.opt'), 900)
        await tap(scr('[data-act="addPlan"]'), 1600)
        await cap('5', '계획에 담겼습니다', '4학년 1학기 로드맵에 <b>심리학의실험연구방법</b>이 계획으로 들어갔습니다.', 3)
        await pg.wait_for_timeout(3200)
        await tap(pg.locator('#tabs [data-tab="home"]'), 900)
        await cap('5', '놓치기 쉬운 항목에서 빠짐', '계획에 담은 과목은 홈의 <b>놓치기 쉬운 항목</b>에서 사라집니다.', 4)
        await scroll_to(scr('.f-miss'), 3600)

        # 끝
        await pg.evaluate("() => window.__card('YON-PLAN', '내가 들은 과목을 기준으로,<br>졸업까지 무엇이 남았는지', '복수전공을 더해도 바뀐 요건과 남은 과목을 한 화면에서 확인합니다.')")
        await pg.wait_for_timeout(4500)
        path = await pg.video.path()
        await ctx.close(); await b.close()
        print(path)

asyncio.run(main())
