"""Stage 42-2 read-only regional link display guard. No network, no DB writes.
Current policy: no regional content is approved; never render regional rule text.
"""
import csv
from pathlib import Path
from urllib.parse import urlsplit
from collections import Counter
 
# Inherited stage40 link candidates; not a live verification. Link only.
LEGACY_LINK_CANDIDATES = frozenset({
    ('서울특별시', '노원구', 'https://www.nowon.kr/www/info/info5/minwon4_03/minwon4_03_04.jsp'),
    ('전남광주통합특별시', '동구', 'https://www.donggu.kr/menu.es?mid=a10408010100'),
    ('전남광주통합특별시', '서구', 'https://www.seogu.gwangju.kr/menu.es?mid=a10308010100'),
    ('전남광주통합특별시', '남구', 'https://www.namgu.gwangju.kr/menu.es?mid=a10501050000'),
    ('전남광주통합특별시', '북구', 'https://bukgu.gwangju.kr/menu.es?mid=a10406020300'),
    ('대구광역시', '동구', 'https://dong.daegu.kr/portal/contents.do?mid=0405130000'),
    ('대구광역시', '남구', 'https://nam.daegu.kr/index.do?menu_id=00000777'),
    ('대구광역시', '북구', 'https://www.buk.daegu.kr/index.do?menu_id=00001791'),
    ('대구광역시', '수성구', 'https://www.suseong.kr/index.do?menu_id=00000359&servletPath=%2Findex.do'),
    ('대구광역시', '달성군', 'https://www.dalseong.daegu.kr/index.do?menu_id=00000365&servletPath=%2Findex.do'),
    ('울산광역시', '동구', 'https://www.donggu.ulsan.kr/donggu/contents/contents.do?mId=7050101'),
    ('울산광역시', '북구', 'https://www.bukgu.ulsan.kr/lay1/S1T192C208/contents.do'),
    ('울산광역시', '울주군', 'https://www.ulju.ulsan.kr/ulju/contents.do?mId=0505010100'),
    ('경상북도', '예천군', 'https://www.ycg.kr/open.content/ko/section/environment/environment/'),
})


# Search-index evidence checked 2026-12-01; no live or rights approval.
# Each override binds the exact original registered URL to a specific alternate.
SUPPLEMENTAL_LINKS = {
    ('서울특별시', '중구'): ('https://www.junggu.seoul.kr/content.do?cmsid=16513', 'https://www.junggu.seoul.kr/content.do?cmsid=14189', '재활용품 안내', '서울특별시 중구'),
    ('서울특별시', '강서구'): ('https://www.gangseo.seoul.kr/env/env010101', 'https://www.gangseo.seoul.kr/env/env010101', '재활용품 안내', '서울특별시 강서구'),
    ('울산광역시', '중구'): ('https://www.junggu.ulsan.kr/index.ulsan?menuCd=DOM_000000105005013001', 'https://www.junggu.ulsan.kr/index.ulsan?menuCd=DOM_000000105005013002', '재활용품 배출 안내', '울산광역시 중구'),
    ('전북특별자치도', '익산시'): ('https://chatbot.gov.kt-aicc.com/client/GCL-03-C-00000002-0001/chat.html', 'https://www.law.go.kr/LSW/ordinInfoP.do?ordinSeq=2176589', '폐기물 관리 조례 (법령 참고)', '국가법령정보센터 · 익산시'),
}

# User-reported links, 2026-12-01. Not independently verified.
# Explicit display-only exceptions, even for existing SOURCE_HOLD records.
# Never fetch the URL or change the original source/rights status.
# Value: old URL, user-provided URL, reported type, department, phone, modified date.
USER_LINKS = {
    ('강원특별자치도', '정선군'): ('https://www.jeongseon.go.kr/portal/partinfo/environment_forest/waste/separationguide', 'https://www.jeongseon.go.kr/portal/partinfo/environment_forest/waste/separationguide', '1', '환경과', '033-560-2339', '2023-01-25'),
    ('충청북도', '단양군'): ('https://www.danyang.go.kr/dy21/856', 'https://www.danyang.go.kr/dy21/856', '2', '환경과', '043-420-2684', None),
    ('부산광역시', '중구'): ('https://www.bsjunggu.go.kr/index.junggu?menuCd=DOM_000000109001001009', 'https://www.bsjunggu.go.kr/index.junggu?menuCd=DOM_000000109001001009', '1', '자원순환과', '051-600-4452', '2024-05-29'),
    ('인천광역시', '영종구'): ('https://www.yeongjong.go.kr/main/content/view.do?sn=276', 'https://www.yeongjong.go.kr/main/content/view.do?sn=288', '1', '자원순환과 생활청소팀', '032-760-7400', '2026-08-18'),
    ('대구광역시', '달서구'): ('https://www.dalseo.daegu.kr/index.do?menu_id=00001251&servletPath=%2Findex.do', 'https://www.dalseo.daegu.kr/index.do?menu_id=00003661', '4', '자원순환과', '053-667-2724', '2026-11-23'),
    ('대구광역시', '중구'): ('https://www.jung.daegu.kr/new/pages/information/page.html?mc=2307', 'https://www.jung.daegu.kr/new/pages/information/page.html?mc=2307', '4', '환경과', '053-661-2714', '2026-08-26'),
    ('전남광주통합특별시', '광산구'): ('https://www.gwangsan.go.kr/contentsView.do?pageId=www832', 'https://www.gwangsan.go.kr/contentsView.do?pageId=www402', '4', '청소행정과', '062-960-8482', '2026-06-30'),
    ('경기도', '동두천시'): ('https://www.ddc.go.kr/ddc/contents.do?key=489', 'https://www.ddc.go.kr/ddc/contents.do?key=489', '4', '자원위생과 자원순환팀', '031-860-2276', None),
    ('경기도', '남양주시'): ('https://www.nyj.go.kr/www/contents.do?key=3004', 'https://www.nyj.go.kr/www/contents.do?key=3004', '3', '자원순환정책팀', '031-590-8280', '2026-06-22'),
    ('충청남도', '당진시'): ('https://www.dangjin.go.kr/kor/sub05_06_04_01.do', 'https://www.dangjin.go.kr/kor/sub05_06_04_01.do', '4', '청소정책팀', '041-350-4315', '2025-03-14'),
    ('경상남도', '통영시'): ('https://www.tongyeong.go.kr/00973/01112/01983.web', 'https://www.tongyeong.go.kr/00973/01112/01983.web', None, '자원순환과 생활폐기물팀', '055-650-1330', None),
}

def read_csv(path, required):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError('필수 CSV 열 누락: ' + Path(path).name)
        return list(reader)


def safe_url(url):
    try:
        p = urlsplit(url)
        return (p.scheme in ('http', 'https') and bool(p.hostname)
                and not p.username and not p.password
                and not any(c.isspace() or ord(c) < 32 for c in url))
    except ValueError:
        return False


class RegionalDisplay:
    def __init__(self, links_path, rights_path):
        links = read_csv(links_path, ['sido','sigungu','official_url'])
        rights = read_csv(rights_path, ['sido','sigungu','source_url','display_mode','link_verified','approved_content','content_approved'])
        self.links = {}
        self.rights = {}
        for r in links:
            k = (r['sido'].strip(), r['sigungu'].strip())
            if k in self.links:
                raise ValueError('지역 중복: ' + str(k))
            self.links[k] = r['official_url'].strip()
        for r in rights:
            k = (r['sido'].strip(), r['sigungu'].strip(), r['source_url'].strip())
            self.rights.setdefault(k, []).append(r)

    def resolve(self, sido, sigungu):
        k = (str(sido).strip(), str(sigungu).strip())
        url = self.links.get(k, '')
        rows = self.rights.get((*k, url), [])
        result = dict(source=' '.join(k), url=None, mode='HOLD', content_allowed=False,
                      message='공식 출처를 확인 중입니다. 해당 지자체에 문의해 주세요.')
        if len(rows) != 1 or not safe_url(url):
            return result
        r = rows[0]
        # A user-supplied navigation link is separate from approval to collect or publish.
        manual = USER_LINKS.get(k)
        if manual and manual[0] == url and safe_url(manual[1]):
            result.update(url=manual[1], mode='LINK_CANDIDATE',
                          link_label='사용자 제공 지자체 안내 주소 열기',
                          link_origin='USER_REPORTED', reported_license=manual[2],
                          department=manual[3], phone=manual[4], modified_date=manual[5],
                          original_display_mode=r['display_mode'],
                          link_verified=False, content_allowed=False,
                          message='사용자가 제공한 안내 주소입니다. 현재 접속 상태와 이용 권한은 별도 검증되지 않았습니다. 기존 출처 검증 상태는 유지되며 본문은 제공하지 않습니다.')
            return result
        if r['display_mode'] == 'SOURCE_HOLD':
            return result
        # Original source must be uniquely matched and not held.
        if r['display_mode'] not in {'LINK_REVIEW_ONLY','REVIEW_ADAPTATION','LINK_ONLY'}:
            return result
        extra = SUPPLEMENTAL_LINKS.get(k)
        if extra and extra[0] == url and safe_url(extra[1]):
            result.update(url=extra[1], source=extra[3], mode='LINK_CANDIDATE',
                          link_label=extra[2], message='공식 검색 결과에서 확인한 참고 링크입니다. 현재 연결 및 이용 권한은 미검증입니다.')
            return result
        # Only registered government-domain links; external chatbot requires manual review.
        host = urlsplit(url).hostname.lower()
        if not host.endswith('.go.kr') and (*k, url) not in LEGACY_LINK_CANDIDATES:
            return result
        if r['display_mode'] not in {'LINK_REVIEW_ONLY','REVIEW_ADAPTATION','LINK_ONLY'}:
            return result
        verified = r['link_verified'].strip().upper() == 'YES'
        result.update(url=url, mode='LINK_VERIFIED' if verified else 'LINK_CANDIDATE',
                      message='공식 안내를 확인해 주세요.' if verified else '등록된 공식 안내 주소입니다. 현재 연결 및 안내 범위는 미검증입니다.')
        return result


def render_regional_notice(st, guard, sido, sigungu):
    """Use in BOTH tabs instead of any previous regional rule renderer."""
    r = guard.resolve(sido, sigungu)
    st.info(r['message'])
    if r['url']:
        st.link_button(r.get('link_label', '등록된 지자체 안내 열기'), r['url'])
    st.caption('출처 기관: ' + r['source'])
    if r.get('link_origin') == 'USER_REPORTED':
        st.caption('공공누리(사용자 확인 기록): ' + ('제' + r['reported_license'] + '유형' if r['reported_license'] else '미확인'))
    st.caption('본 서비스는 비상업적 목적으로 제작되었습니다.')
    return r


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--links', default='region_links.csv')
    p.add_argument('--rights', default='stage14_5_5_rights_review_v2.csv')
    args = p.parse_args()
    g = RegionalDisplay(args.links, args.rights)
    results = [g.resolve(*k) for k in g.links]
    assert all(not r['content_allowed'] for r in results)
    assert all(g.resolve(*e[:2])['url'] == e[2] for e in LEGACY_LINK_CANDIDATES if g.links.get(e[:2]) == e[2] and len(g.rights.get(e, [])) == 1 and g.rights[e][0]['display_mode'] in {'LINK_REVIEW_ONLY','REVIEW_ADAPTATION','LINK_ONLY'})
    assert not any(r['url'] and urlsplit(r['url']).hostname == 'chatbot.gov.kt-aicc.com' for r in results)
    assert g.resolve('없는 지역','없는 지역')['url'] is None
    assert not safe_url('javascript:alert(1)')
    assert not safe_url('https://user:password@example.go.kr')
    for k, extra in SUPPLEMENTAL_LINKS.items():
        if g.links.get(k) == extra[0] and len(g.rights.get((*k, extra[0]), [])) == 1:
            original = g.rights[(*k, extra[0])][0]
            resolved = g.resolve(*k)
            if original['display_mode'] in {'LINK_REVIEW_ONLY','REVIEW_ADAPTATION','LINK_ONLY'}:
                assert resolved['url'] == extra[1] and resolved['mode'] == 'LINK_CANDIDATE'
            else:
                assert resolved['url'] is None
            # A held original never becomes displayable via an override.
            old_mode = original['display_mode']
            original['display_mode'] = 'SOURCE_HOLD'
            assert g.resolve(*k)['url'] is None
            original['display_mode'] = old_mode
    manual_count = 0
    for k, data in USER_LINKS.items():
        if g.links.get(k) != data[0]:
            continue
        result = g.resolve(*k)
        assert result['url'] == data[1]
        assert result['link_origin'] == 'USER_REPORTED'
        assert not result['link_verified'] and not result['content_allowed']
        old_url = g.links[k]
        try:
            g.links[k] = 'https://example.invalid/'
            assert g.resolve(*k)['url'] is None
        finally:
            g.links[k] = old_url
        manual_count += 1
    print('사용자 제공 링크 적용:', manual_count)
    print('지역:', len(results))
    print('표시 상태:', dict(Counter(r['mode'] for r in results)))
    print('지역별 본문 허용:', sum(r['content_allowed'] for r in results))
    for r in results:
        if r['mode']=='HOLD': print('보류:', r['source'])
    print('안전 검사 통과 / DB 및 CSV 수정 없음')
