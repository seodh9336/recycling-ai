import json
import uuid
import hashlib
import io
from datetime import datetime, timezone
from pathlib import Path
from stage42_2_safe_display import RegionalDisplay
from collections import Counter

BACKUP_META = {('강원특별자치도', '정선군', 'https://www.jeongseon.go.kr/portal/partinfo/environment_forest/waste/separationguide'): {'department': '환경과',
                                                                                                              'phone': '033-560-2339'},
 ('경기도', '성남시', 'https://recycle.seongnam.go.kr/guide/copyright'): {'department': '자원순환과 자원재활용팀',
                                                                    'phone': '031-729-3202'},
 ('경기도', '성남시', 'https://recycle.seongnam.go.kr/platforminfo/bulkywaste'): {'department': '자원순환과 자원재활용팀',
                                                                            'phone': '031-729-3202'},
 ('경기도', '성남시', 'https://recycle.seongnam.go.kr/platforminfo/garbagebag'): {'department': '자원순환과 자원재활용팀',
                                                                            'phone': '031-729-3202'},
 ('경기도', '성남시', 'https://recycle.seongnam.go.kr/platforminfo/recycle/etc'): {'department': '자원순환과 자원재활용팀',
                                                                             'phone': '031-729-3202'},
 ('경기도', '성남시', 'https://recycle.seongnam.go.kr/platforminfo/recycle/method'): {'department': '자원순환과 자원재활용팀',
                                                                                'phone': '031-729-3202'},
 ('경기도', '성남시', 'https://recycle.seongnam.go.kr/platforminfo/trash'): {'department': '자원순환과 자원재활용팀',
                                                                       'phone': '031-729-3202'},
 ('경기도', '성남시', 'https://snvision.seongnam.go.kr/22765'): {'department': '자원순환과 자원재활용팀', 'phone': '031-729-3202'},
 ('경기도', '성남시', 'https://snvision.seongnam.go.kr/23054'): {'department': '자원순환과 자원재활용팀', 'phone': '031-729-3202'},
 ('경기도', '성남시', 'https://snvision.seongnam.go.kr/23216'): {'department': '자원순환과 자원재활용팀', 'phone': '031-729-3202'},
 ('경기도', '성남시', 'https://www.data.go.kr/data/15156650/openapi.do'): {'department': '자원순환과 자원재활용팀',
                                                                     'phone': '031-729-3202'},
 ('경기도', '성남시', 'https://www.law.go.kr/LSW/ordinInfoP.do?ordinSeq=2170891'): {'department': '자원순환과 자원재활용팀',
                                                                              'phone': '031-729-3202'},
 ('경기도', '성남시', 'https://www.seongnam.go.kr/bbs010501/405428'): {'phone': '031-729-4722'},
 ('경기도', '성남시', 'https://www.wasteguide.or.kr/front/dischargeMethod/dictionaryView.do?niIdx=538'): {'department': '자원순환과 '
                                                                                                                  '자원재활용팀',
                                                                                                    'phone': '031-729-3202'},
 ('경기도', '수원시', 'https://ksun.suwon.go.kr/submain_view.asp?MenuID=sub04040404'): {'department': '청소자원과',
                                                                                  'phone': '031-5191-3249'},
 ('경기도', '수원시', 'https://paldal.suwon.go.kr/bbsplus/view.asp?bd_gubn=16&code=tbl_bbs_sub200510&dong_gubn=&menuid=&mnuflag=&no=MTU2OTYg&page=6'): {'department': '청소자원과',
                                                                                                                                                  'phone': '031-5191-3249'},
 ('경기도', '수원시', 'https://www.15990903.or.kr/portal/cnts/selectContents.do?cntnts_id=A1000005'): {'department': '청소자원과',
                                                                                                 'phone': '031-5191-3249'},
 ('경기도', '수원시', 'https://www.law.go.kr/LSW/ordinInfoP.do?ordinSeq=2126283'): {'department': '청소자원과',
                                                                              'phone': '031-5191-3249'},
 ('경기도', '수원시', 'https://www.suwon.go.kr/sw-www/deptHome/dep_env/env_03/env_03_11/env_03_01.jsp'): {'department': '청소자원과',
                                                                                                    'phone': '031-5191-3249'},
 ('경기도', '연천군', 'https://www.15990903.or.kr/portal/cnts/selectContents.do?cntnts_id=A1000005'): {'department': '환경보호과 '
                                                                                                               '청소행정담당',
                                                                                                 'phone': '031-839-2253'},
 ('경기도', '연천군', 'https://www.data.go.kr/data/15129445/standard.do'): {'department': '환경보호과 청소행정담당',
                                                                      'phone': '031-839-2253'},
 ('경기도', '연천군', 'https://www.law.go.kr/LSW/ordinInfoP.do?ordinSeq=1953449'): {'department': '환경보호과 청소행정담당',
                                                                              'phone': '031-839-2253'},
 ('경기도', '연천군', 'https://www.yeoncheon.go.kr/www/contents.do?key=3502'): {'department': '환경보호과 청소행정담당',
                                                                          'phone': '031-839-2253'},
 ('경기도', '연천군', 'https://www.yeoncheon.go.kr/www/contents.do?key=3503'): {'department': '환경보호과 청소행정담당',
                                                                          'phone': '031-839-2253'},
 ('경기도', '연천군', 'https://www.yeoncheon.go.kr/www/selectBbsNttView.do?bbsNo=129&key=3389&nttNo=20308'): {'department': '환경보호과 '
                                                                                                                      '청소행정담당',
                                                                                                        'phone': '031-839-2253'},
 ('경기도', '연천군', 'https://www.yeoncheon.go.kr/www/selectBbsNttView.do?bbsNo=29&key=3398&nttNo=67999'): {'department': '환경보호과 '
                                                                                                                     '청소행정담당',
                                                                                                       'phone': '031-839-2253'},
 ('경상북도', '성주군', 'https://www.sj.go.kr/page.do?mnu_uid=3954'): {'department': '자원순환사업소 자원순환팀',
                                                                'phone': '054-930-6193, 6194'},
 ('경상북도', '안동시', 'https://www.andong.go.kr/portal/contents.do?mId=0607030000'): {'department': '자원순환과',
                                                                                 'phone': '054-840-5289'},
 ('대구광역시', '군위군', 'https://www.elis.go.kr/allalr/selectAlrBdtOne?alrNo=27720108291009&histNo=009&menuNm=main'): {'phone': '054-380-7946'},
 ('대구광역시', '군위군', 'https://www.gunwi.go.kr/ko/page.do?mnu_uid=223&'): {'department': '환경과',
                                                                       'phone': '054-380-7947'},
 ('대구광역시', '군위군', 'https://www.gunwi.go.kr/ko/page.do?mnu_uid=296&'): {'department': '환경과',
                                                                       'phone': '054-380-7947'},
 ('대구광역시', '남구', 'https://www.nam.daegu.kr/index.do?menu_id=00000777'): {'department': '녹색환경과',
                                                                         'phone': '053-664-2722'},
 ('대구광역시', '남구', 'https://www.nam.daegu.kr/index.do?menu_id=00000835'): {'phone': '053-626-2116'},
 ('대전광역시', '동구', 'https://donggu.go.kr/dg/download/viewer/1629766292712/index.html'): {'department': '환경과',
                                                                                       'phone': '042-251-4573'},
 ('대전광역시', '동구', 'https://www.donggu.go.kr/dg/kor/article/noticeDong10/143619'): {'department': '환경과',
                                                                                  'phone': '042-251-4573'},
 ('대전광역시', '동구', 'https://www.donggu.go.kr/dg/kor/article/noticeDong13/142796'): {'department': '판암1동',
                                                                                  'phone': '042-259-7294'},
 ('대전광역시', '동구', 'https://www.donggu.go.kr/dg/kor/article/noticeDong6/143612'): {'phone': '042-259-7594'},
 ('대전광역시', '동구', 'https://www.donggu.go.kr/dg/kor/contents/618'): {'department': '환경과', 'phone': '042-251-4573'},
 ('부산광역시', '동래구', 'https://www.dongnae.go.kr/index.dongnae?menuCd=DOM_000000105009001003'): {'phone': '051-552-1022 '
                                                                                                      '/ '
                                                                                                      '051-524-1025'},
 ('부산광역시', '동래구', 'https://www.dongnae.go.kr/index.dongnae?menuCd=DOM_000000105009001004'): {'department': '자원순환과',
                                                                                             'phone': '051-550-4451'},
 ('부산광역시', '서구', 'https://bsseogu.go.kr/index.bsseogu?menuCd=DOM_000000102004002001'): {'phone': '051-240-4454'},
 ('부산광역시', '서구', 'https://www.bsseogu.go.kr/index.bsseogu?menuCd=DOM_000000102004002006&cpath='): {'department': '청소행정과',
                                                                                                   'phone': '051-240-4432'},
 ('부산광역시', '중구', 'https://www.bsjunggu.go.kr/index.junggu?menuCd=DOM_000000109001001009'): {'department': '자원순환과',
                                                                                            'phone': '051-600-4452'},
 ('부산광역시', '중구', 'https://www.bsjunggu.go.kr/index.junggu?menuCd=DOM_000000109001001012'): {'phone': '051-600-4434'},
 ('서울특별시', '동대문구', 'https://www.ddm.go.kr/www/contents.do?key=82'): {'phone': '02-2127-4620'},
 ('서울특별시', '동대문구', 'https://www.ddm.go.kr/www/contents.do?key=860'): {'department': '청소행정과 자원순환팀',
                                                                      'phone': '02-2127-4379'},
 ('서울특별시', '동대문구', 'https://www.ddm.go.kr/www/selectBbsNttView.do?bbsNo=38&key=198&nttNo=129980'): {'phone': '02-2127-4727'},
 ('서울특별시', '서대문구', 'https://www.sdm.go.kr/civil/print/waste/procedures.do'): {'department': '청소행정과(청소작업팀)',
                                                                              'phone': '02-330-1376'},
 ('서울특별시', '서대문구', 'https://www.sdm.go.kr/health/board/1/10410?activeMenu=0104010000'): {'phone': '02-330-1843'},
 ('서울특별시', '송파구', 'https://www.songpa.go.kr/www/contents.do?key=3153&'): {'department': '자원활용과 재활용팀',
                                                                          'phone': '02-2147-6377~6379'},
 ('서울특별시', '종로구', 'https://www.jongno.go.kr/Main.do?menuId=1365&menuNo=1365'): {'department': '청소행정과',
                                                                                'phone': '02-2148-2394'},
 ('인천광역시', '강화군', 'https://www.ganghwa.go.kr/main/part/clean/detritus.jsp'): {'department': '환경위생과 청소행정팀',
                                                                              'phone': '032-930-3058'},
 ('인천광역시', '강화군', 'https://www.ganghwa.go.kr/main/part/clean/detritus_recycle.jsp'): {'phone': '032-930-3058'},
 ('인천광역시', '검단구', 'https://www.geomdan.go.kr/clinic/bbs/bbsMsgDetail.do?bcd=health_news&msg_seq=2923&pgno=1'): {'department': '자원순환과 '
                                                                                                                              '자원순환팀',
                                                                                                                'phone': '032-726-6930'},
 ('인천광역시', '검단구', 'https://www.geomdan.go.kr/main/part/clean/detritus.jsp'): {'department': '자원순환과 자원순환팀',
                                                                              'phone': '032-726-6930'},
 ('인천광역시', '검단구', 'https://www.geomdan.go.kr/main/part/clean/detritus_flammable.jsp'): {'department': '자원순환과 '
                                                                                                      '자원순환팀',
                                                                                        'phone': '032-726-6930'},
 ('인천광역시', '검단구', 'https://www.geomdan.go.kr/main/part/clean/detritus_recycle.jsp'): {'department': '자원순환과 자원순환팀',
                                                                                      'phone': '032-726-6930'},
 ('인천광역시', '검단구', 'https://www.incheon.go.kr/infohub/HUB060301'): {'department': '자원순환과 자원순환팀',
                                                                   'phone': '032-726-6930'},
 ('인천광역시', '계양구', 'https://council.gyeyang.go.kr/viewer/minutes/7348.do'): {'department': '청소행정과 재활용팀',
                                                                            'phone': '032-450-5451'},
 ('인천광역시', '계양구', 'https://council.gyeyang.go.kr/viewer/minutes/7856.do'): {'department': '청소행정과 재활용팀',
                                                                            'phone': '032-450-5451'},
 ('인천광역시', '계양구', 'https://www.gyeyang.go.kr/open_content/main/part/clean/recycle_how.jsp'): {'department': '청소행정과 '
                                                                                                            '재활용팀',
                                                                                              'phone': '032-450-5451'},
 ('인천광역시', '계양구', 'https://www.wasteguide.or.kr/front/bbsList.do?bbsId=BBS_0003'): {'department': '청소행정과 재활용팀',
                                                                                    'phone': '032-450-5451'},
 ('인천광역시', '계양구', 'https://www.wasteguide.or.kr/front/dischargeMethod/dictionaryView.do?niIdx=529'): {'department': '청소행정과 '
                                                                                                                    '재활용팀',
                                                                                                      'phone': '032-450-5451'},
 ('인천광역시', '남동구', 'https://biz.namdong.go.kr/bbs/bbsMsgDetail.do?bcd=dong_notice&msg_seq=2030&pgno=3249'): {'department': '청소행정과',
                                                                                                            'phone': '032-453-2550'},
 ('인천광역시', '남동구', 'https://www.data.go.kr/data/15074640/fileData.do'): {'department': '청소행정과',
                                                                        'phone': '032-453-2550'},
 ('인천광역시', '남동구', 'https://www.namdong.go.kr/main/area/clean/garbage.jsp'): {'department': '청소행정과',
                                                                             'phone': '032-453-2550'},
 ('인천광역시', '남동구', 'https://www.namdong.go.kr/main/area/clean/recycle/intro.jsp'): {'department': '청소행정과',
                                                                                   'phone': '032-453-2550'},
 ('인천광역시', '영종구', 'https://www.data.go.kr/data/15074630/fileData.do'): {'department': '자원순환과 생활청소팀',
                                                                        'phone': '032-760-7400'},
 ('인천광역시', '영종구', 'https://www.yeongjong.go.kr/main/content/view.do?sn=276'): {'department': '자원순환과 생활청소팀',
                                                                               'phone': '032-760-7400'},
 ('인천광역시', '영종구', 'https://www.yeongjong.go.kr/main/content/view.do?sn=288'): {'phone': '032-760-7410'},
 ('인천광역시', '옹진군', 'https://www.ongjin.go.kr/open_content/main/environment/cleaning/excretion.jsp'): {'department': '환경위생과 '
                                                                                                                   '청소행정',
                                                                                                     'phone': '032-899-2625'},
 ('인천광역시', '옹진군', 'https://www.ongjin.go.kr/open_content/main/environment/cleaning/recycle.jsp'): {'department': '환경위생과 '
                                                                                                                 '청소행정',
                                                                                                   'phone': '032-899-2625'},
 ('전남광주통합특별시', '곡성군', 'https://www.gokseong.go.kr/kr/subPage.do?menuNo=103004002001'): {'department': '환경과 환경자원',
                                                                                        'phone': '061-360-8522'},
 ('전남광주통합특별시', '곡성군', 'https://www.gokseong.go.kr/kr/subPage.do?menuNo=103004002003'): {'department': '환경과 환경자원',
                                                                                        'phone': '061-360-8522'},
 ('전남광주통합특별시', '곡성군', 'https://www.gokseong.go.kr/kr/subPage.do?menuNo=103004004000'): {'phone': '061-360-8529'},
 ('전남광주통합특별시', '진도군', 'https://www.jindo.go.kr/home/sub.cs?m=334'): {},
 ('전북특별자치도', '무주군', 'https://www.muju.go.kr/planweb/board/view.9is?dataUid=ff8080818055f04a01825e57ec701401&page=1&boardUid=ff80808170d1c8cf0170f7188d3913c2&contentUid=ff80808170d1c8cf0170f71d1a2b13e7'): {'phone': '063-320-2336'},
 ('충청남도', '서산시', 'https://www.seosan.go.kr/www/contents.do?key=1568'): {'department': '자원순환과',
                                                                        'phone': '041-660-2050'},
 ('충청북도', '단양군', 'https://danyang.go.kr/dy21/856'): {'department': '환경과', 'phone': '043-420-2684'}}
BACKUP_REGION_TYPE = {('강원특별자치도', '정선군'): '1',
 ('경기도', '성남시'): '1',
 ('경기도', '수원시'): '1',
 ('경기도', '연천군'): '1',
 ('경상북도', '성주군'): '1',
 ('경상북도', '안동시'): '1',
 ('대구광역시', '군위군'): '1',
 ('대구광역시', '남구'): '1',
 ('대전광역시', '동구'): '1',
 ('부산광역시', '동래구'): '1',
 ('부산광역시', '서구'): '1',
 ('부산광역시', '중구'): '1',
 ('서울특별시', '동대문구'): '1',
 ('서울특별시', '서대문구'): '1',
 ('서울특별시', '송파구'): '1',
 ('서울특별시', '종로구'): '1',
 ('인천광역시', '강화군'): '1',
 ('인천광역시', '검단구'): '1',
 ('인천광역시', '계양구'): '1',
 ('인천광역시', '남동구'): '1',
 ('인천광역시', '서해구'): '2',
 ('인천광역시', '영종구'): '1',
 ('인천광역시', '옹진군'): '1',
 ('전남광주통합특별시', '곡성군'): '1',
 ('전남광주통합특별시', '진도군'): '1',
 ('전북특별자치도', '무주군'): '2',
 ('충청남도', '서산시'): '1',
 ('충청북도', '단양군'): '2'}
BACKUP_RULE_COUNT = {('경기도', '성남시'): 30,
 ('경기도', '수원시'): 44,
 ('경기도', '연천군'): 20,
 ('대구광역시', '군위군'): 14,
 ('대전광역시', '동구'): 16,
 ('부산광역시', '서구'): 15,
 ('부산광역시', '중구'): 15,
 ('서울특별시', '송파구'): 16,
 ('인천광역시', '강화군'): 13,
 ('인천광역시', '검단구'): 16,
 ('인천광역시', '계양구'): 14,
 ('인천광역시', '남동구'): 17,
 ('인천광역시', '영종구'): 16,
 ('인천광역시', '옹진군'): 13,
 ('전남광주통합특별시', '곡성군'): 4,
 ('전남광주통합특별시', '진도군'): 7}

RECOVERED_META = {('강원특별자치도', '삼척시', 'https://www.samcheok.go.kr/specialty/00469/03294.web'): {'department': '환경과',
                                                                              'phone': '033-570-3336~8',
                                                                              'record_origin': '기존 DB 페이지 기록'},
 ('강원특별자치도', '양양군', 'https://www.yangyang.go.kr/gw/portal/yyc_partinfo_envi_recy'): {'department': '환경과 자원순환',
                                                                                     'phone': '033-670-2186',
                                                                                     'record_origin': '기존 DB 페이지 '
                                                                                                      '기록'},
 ('강원특별자치도', '횡성군', 'https://www.hsg.go.kr/www/contents.do?key=1310'): {'department': '환경자원사업소 자원순환팀',
                                                                        'phone': '033-340-5932',
                                                                        'record_origin': '기존 DB 페이지 기록'},
 ('경기도', '가평군', 'http://www.gp.go.kr/portal/contents.do?key=676'): {'department': '환경미화팀',
                                                                    'phone': '031-580-2552',
                                                                    'record_origin': '기존 DB 페이지 기록'},
 ('경기도', '고양시', 'https://www.goyang.go.kr/www/www03/www03_3/www03_3_2/www03_3_2_tab1.jsp'): {'department': '자원순환과 '
                                                                                                           '자원재활용팀',
                                                                                             'phone': '031-8075-2708',
                                                                                             'record_origin': '기존 '
                                                                                                              'DB '
                                                                                                              '페이지 '
                                                                                                              '기록'},
 ('경기도', '과천시', 'https://www.gccity.go.kr/dept/contents.do?mId=0604030100'): {'department': '자원위생과',
                                                                              'phone': '02-3677-2251',
                                                                              'record_origin': '기존 DB 페이지 기록'},
 ('경기도', '광명시', 'https://www.gm.go.kr/pt/partInfo/en/cleaning/lfgarbage/PTMN217.jsp'): {'department': '탄소중립과 '
                                                                                                      '기후의병지원센터',
                                                                                        'phone': '02-2680-0963',
                                                                                        'record_origin': '기존 DB '
                                                                                                         '페이지 기록'},
 ('경기도', '광주시', 'https://www.gjcity.go.kr/depart/contents.do?mId=0901010100'): {'department': '자원순환과',
                                                                                'phone': '031-760-4687',
                                                                                'record_origin': '기존 DB 페이지 기록'},
 ('경기도', '동두천시', 'https://www.ddc.go.kr/ddc/contents.do?key=489'): {},
 ('경기도', '수원시', 'https://www.suwon.go.kr/sw-www/deptHome/dep_env/env_03/env_03_11/env_03_01.jsp'): {'department': '청소자원과',
                                                                                                    'phone': '031-5191-3249',
                                                                                                    'record_origin': '기존 '
                                                                                                                     'DB '
                                                                                                                     '페이지 '
                                                                                                                     '기록'},
 ('경기도', '시흥시', 'https://www.siheung.go.kr/portal/contents.do?mId=0703010100'): {'department': '자원순환과',
                                                                                 'phone': '031-310-3105',
                                                                                 'record_origin': '기존 DB 페이지 기록'},
 ('경기도', '여주시', 'https://www.yeoju.go.kr/www/contents.do?key=565'): {'department': '자원순환과',
                                                                     'phone': '031-887-2686',
                                                                     'record_origin': '기존 DB 페이지 기록'},
 ('경기도', '의왕시', 'http://www.uiwang.go.kr/UWKORENV0312'): {'department': '자원관리과 청소행정팀',
                                                          'phone': '031-345-2844',
                                                          'record_origin': '기존 DB 페이지 기록'},
 ('경상남도', '거제시', 'https://www.geoje.go.kr/index.geoje?menuCd=DOM_000008906012001011&cpath='): {'department': '환경녹지국 '
                                                                                                             '자원순환과 '
                                                                                                             '청소행정팀',
                                                                                               'phone': '055-639-4811',
                                                                                               'record_origin': '기존 '
                                                                                                                'DB '
                                                                                                                '페이지 '
                                                                                                                '기록'},
 ('경상남도', '거창군', 'https://www.geochang.go.kr/00608/00749/00769.web'): {'department': '환경과 자원순환담당',
                                                                       'phone': '055-940-3503',
                                                                       'record_origin': '기존 DB 페이지 기록'},
 ('경상남도', '고성군', 'https://www.goseong.go.kr/environment/index.goseong?menuCd=DOM_000000903001000000'): {'department': '문화환경국 '
                                                                                                                      '환경과 '
                                                                                                                      '자원순환담당',
                                                                                                        'record_origin': '기존 '
                                                                                                                         'DB '
                                                                                                                         '페이지 '
                                                                                                                         '기록'},
 ('경상남도', '남해군', 'https://www.namhae.go.kr/depart/Index.do?c=DE0702010000'): {'department': '환경과 자원순환팀',
                                                                              'phone': '055-860-3261',
                                                                              'record_origin': '기존 DB 페이지 기록'},
 ('경상남도', '밀양시', 'https://www.miryang.go.kr/web/index.do?mnNo=50201010000'): {'department': '환경관리과 청소행정담당',
                                                                              'phone': '055-359-5324',
                                                                              'record_origin': '기존 DB 페이지 기록'},
 ('경상남도', '사천시', 'https://www.sacheon.go.kr/life/00330/01776.web'): {'department': '환경사업소 청소팀',
                                                                     'phone': '055-831-5610',
                                                                     'record_origin': '기존 DB 페이지 기록'},
 ('경상남도', '창녕군', 'https://www.cng.go.kr/00599/01290/01292.web'): {'department': '환경위생과 자원순환팀',
                                                                  'phone': '055-530-1621',
                                                                  'record_origin': '기존 DB 페이지 기록'},
 ('경상남도', '통영시', 'https://www.tongyeong.go.kr/00973/01112/01983.web'): {},
 ('경상남도', '하동군', 'https://www.hadong.go.kr/specialty/00219/00474.web'): {'department': '환경보호과 자원순환담당',
                                                                         'phone': '055-880-2581',
                                                                         'record_origin': '기존 DB 페이지 기록'},
 ('경상남도', '함안군', 'https://www.haman.go.kr/01651/01653/01709.web'): {'department': '환경과 자원담당',
                                                                    'phone': '055-580-2411',
                                                                    'record_origin': '기존 DB 페이지 기록'},
 ('경상남도', '함양군', 'https://www.hygn.go.kr/01666/01933/01965.web'): {'department': '환경정책과 자원순환담당',
                                                                   'phone': '055-960-6130',
                                                                   'record_origin': '기존 DB 페이지 기록'},
 ('경상남도', '합천군', 'https://www.hc.go.kr/05754/06019/06039.web'): {'department': '환경위생과 자원순환담당',
                                                                 'phone': '055-930-3304',
                                                                 'record_origin': '기존 DB 페이지 기록'},
 ('경상북도', '경주시', 'https://www.gyeongju.go.kr/area/page.do?mnu_uid=4506&'): {'department': '자원순환과',
                                                                            'phone': '054-779-6692',
                                                                            'record_origin': '기존 DB 페이지 기록'},
 ('경상북도', '구미시', 'https://www.gumi.go.kr/life/contents.do?mid=0401060000'): {'department': '자원순환과',
                                                                             'phone': '054-480-5206',
                                                                             'record_origin': '기존 DB 페이지 기록'},
 ('경상북도', '김천시', 'https://www.gc.go.kr/portal/contents.do?mId=1414030000'): {'department': '자원순환과',
                                                                             'phone': '054-420-6194',
                                                                             'record_origin': '기존 DB 페이지 기록'},
 ('경상북도', '봉화군', 'https://www.bonghwa.go.kr/depart/contents.do?mid=0803000000'): {'department': '녹색환경과 자원순환팀',
                                                                                  'phone': '054-679-6411',
                                                                                  'record_origin': '기존 DB 페이지 기록'},
 ('경상북도', '상주시', 'https://www.sangju.go.kr/civil/page/16450/11064.tc'): {'department': '환경관리과',
                                                                         'phone': '054-537-7366',
                                                                         'record_origin': '기존 DB 페이지 기록'},
 ('경상북도', '성주군', 'https://www.sj.go.kr/page.do?mnu_uid=3952&'): {'department': '자원순환사업소 자원순환팀',
                                                                 'phone': '054-930-6193, 6194',
                                                                 'record_origin': '기존 DB 페이지 기록'},
 ('경상북도', '안동시', 'https://www.andong.go.kr/portal/contents.do?mId=0607030000'): {'department': '자원순환과',
                                                                                 'phone': '054-840-5289',
                                                                                 'record_origin': '기존 DB 페이지 기록'},
 ('경상북도', '영덕군', 'https://www.yd.go.kr/?p=604'): {'department': '환경위생과',
                                                  'phone': '054-730-6194',
                                                  'record_origin': '기존 DB 페이지 기록'},
 ('경상북도', '영양군', 'https://www.yyg.go.kr/www/welfare/life_info/waste_discharge'): {'department': '경제건설국 환경보전과 '
                                                                                                '환경미화팀',
                                                                                  'phone': '054-680-6521',
                                                                                  'record_origin': '기존 DB 페이지 기록'},
 ('경상북도', '영천시', 'https://www.yc.go.kr/depart/contents.do?mId=0505010000'): {'department': '자원순환과 청소행정팀',
                                                                             'phone': '054-330-6193',
                                                                             'record_origin': '기존 DB 페이지 기록'},
 ('경상북도', '예천군', 'https://www.ycg.kr/open.content/ko/section/environment/environment/'): {'department': '환경관리과 '
                                                                                                        '폐기물관리팀',
                                                                                          'phone': '054-650-6193',
                                                                                          'record_origin': '기존 DB '
                                                                                                           '페이지 '
                                                                                                           '기록'},
 ('경상북도', '울릉군', 'https://www.ulleung.go.kr/ko/page.do?mnu_uid=1580&'): {'department': '환경위생과 환경미화팀',
                                                                         'phone': '054-790-6186',
                                                                         'record_origin': '기존 DB 페이지 기록'},
 ('경상북도', '의성군', 'https://www.usc.go.kr/ko/page.do?mnu_uid=565&'): {'department': '환경축산과',
                                                                    'phone': '054-830-6571',
                                                                    'record_origin': '기존 DB 페이지 기록'},
 ('경상북도', '청도군', 'https://www.cheongdo.go.kr/environmental/contents.do?mid=0201000000'): {'department': '환경산림과 '
                                                                                                        '자원순환팀',
                                                                                          'phone': '054-370-2193',
                                                                                          'record_origin': '기존 DB '
                                                                                                           '페이지 '
                                                                                                           '기록'},
 ('경상북도', '청송군', 'https://www.cs.go.kr/specialty/00003172/00003282.web'): {'department': '환경관리과',
                                                                           'phone': '054-870-6185',
                                                                           'record_origin': '기존 DB 페이지 기록'},
 ('경상북도', '칠곡군', 'https://www.chilgok.go.kr/portal/contents.do?mId=1108010100'): {'department': '환경관리과',
                                                                                  'phone': '054-979-6722',
                                                                                  'record_origin': '기존 DB 페이지 기록'},
 ('대구광역시', '군위군', 'https://www.gunwi.go.kr/ko/page.do?mnu_uid=223&'): {'department': '환경과',
                                                                       'phone': '054-380-7947',
                                                                       'record_origin': '기존 DB 페이지 기록'},
 ('대구광역시', '남구', 'https://nam.daegu.kr/index.do?menu_id=00000777'): {'department': '녹색환경과',
                                                                     'phone': '053-664-2722',
                                                                     'record_origin': '기존 DB 페이지 기록'},
 ('대구광역시', '동구', 'https://dong.daegu.kr/portal/contents.do?mid=0405130000'): {'department': '청소자원과',
                                                                              'phone': '053-662-2715',
                                                                              'record_origin': '기존 DB 페이지 기록'},
 ('대구광역시', '북구', 'https://www.buk.daegu.kr/index.do?menu_id=00001791'): {'department': '자원순환과',
                                                                         'phone': '053-665-2498, 2585',
                                                                         'record_origin': '기존 DB 페이지 기록'},
 ('대구광역시', '서구', 'https://www.dgs.go.kr/portal/contents.do?mid=0207090000'): {'department': '생활환경과',
                                                                              'phone': '053-663-2723',
                                                                              'record_origin': '기존 DB 페이지 기록'},
 ('대전광역시', '서구', 'https://www.seogu.go.kr/kor/sub06_11_01_01.do'): {'department': '자원순환과',
                                                                    'phone': '042-288-3575',
                                                                    'record_origin': '기존 DB 페이지 기록'},
 ('대전광역시', '유성구', 'https://www.yuseong.go.kr/kor/sub07_11_03_01.do'): {'department': '자원순환과 자원순환팀',
                                                                       'phone': '042-611-2356',
                                                                       'record_origin': '기존 DB 페이지 기록'},
 ('대전광역시', '중구', 'https://www.djjunggu.go.kr/kr/sub06_05_09_01.do'): {'department': '기후환경과',
                                                                      'phone': '042-606-7296',
                                                                      'record_origin': '기존 DB 페이지 기록'},
 ('부산광역시', '강서구', 'https://www.bsgangseo.go.kr/portal/contents.do?mid=0304010100'): {'department': '자원순환과',
                                                                                     'phone': '051-970-4435',
                                                                                     'record_origin': '기존 DB 페이지 '
                                                                                                      '기록'},
 ('부산광역시', '금정구', 'https://www.geumjeong.go.kr/index.geumj?menuCd=DOM_000000133007000000'): {'department': '자원순환과',
                                                                                             'phone': '051-519-4432',
                                                                                             'record_origin': '기존 '
                                                                                                              'DB '
                                                                                                              '페이지 '
                                                                                                              '기록'},
 ('부산광역시', '기장군', 'https://www.gijang.go.kr/index.gijang?menuCd=DOM_000000104006001000'): {'department': '문화환경국 '
                                                                                                         '청소자원과',
                                                                                           'phone': '051-709-4435',
                                                                                           'record_origin': '기존 '
                                                                                                            'DB '
                                                                                                            '페이지 '
                                                                                                            '기록'},
 ('부산광역시', '부산진구', 'https://www.busanjin.go.kr/index.busanjin?menuCd=DOM_000000105006002003'): {'department': '문화경제국 '
                                                                                                              '자원순환과',
                                                                                                'phone': '051-605-4455',
                                                                                                'record_origin': '기존 '
                                                                                                                 'DB '
                                                                                                                 '페이지 '
                                                                                                                 '기록'},
 ('부산광역시', '북구', 'https://www.bsbukgu.go.kr/index.bsbukgu?menuCd=DOM_000000103005001003&cpath='): {'department': '자원순환과',
                                                                                                   'phone': '051-309-4434',
                                                                                                   'record_origin': '기존 '
                                                                                                                    'DB '
                                                                                                                    '페이지 '
                                                                                                                    '기록'},
 ('부산광역시', '사상구', 'https://www.sasang.go.kr/index.sasang?menuCd=DOM_000000110001001000'): {'department': '청소행정과',
                                                                                           'phone': '051-310-4332',
                                                                                           'record_origin': '기존 '
                                                                                                            'DB '
                                                                                                            '페이지 '
                                                                                                            '기록'},
 ('부산광역시', '사하구', 'https://www.saha.go.kr/portal/contents.do?mId=0405050000'): {'department': '자원순환과',
                                                                                'phone': '051-220-4432',
                                                                                'record_origin': '기존 DB 페이지 기록'},
 ('부산광역시', '수영구', 'https://www.suyeong.go.kr/index.suyeong?menuCd=DOM_000000205003000000'): {'department': '자원순환과',
                                                                                             'phone': '051-610-4451',
                                                                                             'record_origin': '기존 '
                                                                                                              'DB '
                                                                                                              '페이지 '
                                                                                                              '기록'},
 ('부산광역시', '연제구', 'https://www.yeonje.go.kr/portal/contents.do?mId=0602020100'): {'department': '자원순환과',
                                                                                  'phone': '051-665-4432',
                                                                                  'record_origin': '기존 DB 페이지 기록'},
 ('부산광역시', '영도구', 'https://www.yeongdo.go.kr/00672/01898/00863.web'): {'department': '청소행정과',
                                                                       'phone': '051-419-4432',
                                                                       'record_origin': '기존 DB 페이지 기록'},
 ('부산광역시', '해운대구', 'https://www.haeundae.go.kr/index.do?menuCd=DOM_000000102014004000'): {'department': '자원순환과',
                                                                                          'phone': '051-749-4455',
                                                                                          'record_origin': '기존 DB '
                                                                                                           '페이지 '
                                                                                                           '기록'},
 ('서울특별시', '강동구', 'https://www.gangdong.go.kr/web/newportal/contents/gdp_005_004_010_001'): {'department': '청소행정과 '
                                                                                                           '도시청결팀',
                                                                                             'phone': '02-3425-5870',
                                                                                             'record_origin': '2026-12-01 '
                                                                                                              '공식 '
                                                                                                              '페이지 '
                                                                                                              '직접 '
                                                                                                              '확인'},
 ('서울특별시', '강서구', 'https://www.gangseo.seoul.kr/env/env010101'): {'department': '자원순환과',
                                                                  'phone': '02-2600-4242',
                                                                  'record_origin': '기존 DB 페이지 기록'},
 ('서울특별시', '관악구', 'https://www.gwanak.go.kr/site/gwanak/07/10703010100002016051206.jsp'): {'department': '청소행정과',
                                                                                           'phone': '02-879-6211',
                                                                                           'record_origin': '2026-12-01 '
                                                                                                            '공식 '
                                                                                                            '페이지 '
                                                                                                            '직접 '
                                                                                                            '확인'},
 ('서울특별시', '광진구', 'https://www.gwangjin.go.kr/portal/main/contents.do?menuNo=200838'): {},
 ('서울특별시', '구로구', 'https://www.guro.go.kr/www/contents.do?key=2694&'): {'department': '청소행정과',
                                                                        'phone': '02-860-2899',
                                                                        'record_origin': '2026-12-01 공식 페이지 직접 '
                                                                                         '확인'},
 ('서울특별시', '금천구', 'https://www.geumcheon.go.kr/portal/contents.do?key=812'): {'department': '청소행정과',
                                                                              'phone': '02-2627-1472',
                                                                              'record_origin': '2026-12-01 공식 페이지 '
                                                                                               '직접 확인'},
 ('서울특별시', '노원구', 'https://www.nowon.kr/www/info/info5/minwon4_03/minwon4_03_04.jsp'): {'department': '자원순환과',
                                                                                        'phone': '02-2116-3812',
                                                                                        'record_origin': '2026-12-01 '
                                                                                                         '공식 페이지 '
                                                                                                         '직접 확인'},
 ('서울특별시', '도봉구', 'https://www.dobong.go.kr/subsite/waste/Contents.asp?code=10007358'): {'department': '자원순환과',
                                                                                         'phone': '02-2091-3266',
                                                                                         'record_origin': '기존 DB '
                                                                                                          '페이지 '
                                                                                                          '기록'},
 ('서울특별시', '동대문구', 'https://www.ddm.go.kr/www/contents.do?key=860'): {'department': '청소행정과 자원순환팀',
                                                                      'phone': '02-2127-4379',
                                                                      'record_origin': '2026-12-01 공식 페이지 직접 확인'},
 ('서울특별시', '동작구', 'https://www.dongjak.go.kr/portal/main/contents.do?menuNo=200589'): {'department': '청소행정과 청소행정팀',
                                                                                       'phone': '02-820-1325',
                                                                                       'record_origin': '기존 DB '
                                                                                                        '페이지 기록'},
 ('서울특별시', '마포구', 'https://www.mapo.go.kr/site/main/content/mapo05060501'): {'phone': '02-3153-9200',
                                                                             'record_origin': '2026-12-01 공식 페이지 '
                                                                                              '직접 확인'},
 ('서울특별시', '서대문구', 'https://www.sdm.go.kr/civil/type/household.do'): {},
 ('서울특별시', '양천구', 'https://www.yangcheon.go.kr/site/yangcheon/ex/bbs/List.do?cbIdx=279'): {'department': '청소행정과',
                                                                                           'phone': '02-2620-3420',
                                                                                           'record_origin': '기존 '
                                                                                                            'DB '
                                                                                                            '페이지 '
                                                                                                            '기록'},
 ('서울특별시', '용산구', 'https://www.yongsan.go.kr/portal/main/contents.do?menuNo=200680'): {'department': '청소행정과',
                                                                                       'phone': '02-2199-7300',
                                                                                       'record_origin': '기존 DB '
                                                                                                        '페이지 기록'},
 ('서울특별시', '은평구', 'https://www.ep.go.kr/www/contents.do?key=1239'): {'department': '자원순환과 청소행정팀',
                                                                     'phone': '02-351-7562~7566',
                                                                     'record_origin': '기존 DB 페이지 기록'},
 ('울산광역시', '북구', 'https://www.bukgu.ulsan.kr/lay1/S1T192C208/contents.do'): {'department': '자원순환과',
                                                                             'phone': '052-241-7804',
                                                                             'record_origin': '기존 DB 페이지 기록'},
 ('울산광역시', '울주군', 'https://www.ulju.ulsan.kr/ulju/contents.do?mId=0505010100'): {'department': '자원위생과',
                                                                                 'phone': '052-204-2172',
                                                                                 'record_origin': '기존 DB 페이지 기록'},
 ('인천광역시', '강화군', 'https://www.ganghwa.go.kr/main/part/clean/detritus.jsp'): {'department': '환경위생과 청소행정팀',
                                                                              'phone': '032-930-3058',
                                                                              'record_origin': '기존 DB 페이지 기록'},
 ('인천광역시', '검단구', 'https://www.geomdan.go.kr/main/part/clean/detritus.jsp'): {'department': '자원순환과 자원순환팀',
                                                                              'phone': '032-726-6930',
                                                                              'record_origin': '기존 DB 페이지 기록'},
 ('인천광역시', '계양구', 'https://www.gyeyang.go.kr/open_content/main/part/clean/recycle_how.jsp'): {'department': '청소행정과 '
                                                                                                            '재활용팀',
                                                                                              'phone': '032-450-5451',
                                                                                              'record_origin': '기존 '
                                                                                                               'DB '
                                                                                                               '페이지 '
                                                                                                               '기록'},
 ('인천광역시', '부평구', 'https://www.icbp.go.kr/main/life/clean/disposables_workplaces.jsp'): {'department': '자원순환과 '
                                                                                                       '재활용팀',
                                                                                         'phone': '032-509-6630',
                                                                                         'record_origin': '기존 DB '
                                                                                                          '페이지 '
                                                                                                          '기록'},
 ('인천광역시', '서해구', 'https://www.seohae.go.kr/open_content/main/part/clean/detritus.jsp'): {'department': '자원순환과 '
                                                                                                        '자원순환팀',
                                                                                          'phone': '032-560-4390',
                                                                                          'record_origin': '기존 DB '
                                                                                                           '페이지 '
                                                                                                           '기록'},
 ('인천광역시', '연수구', 'https://www.yeonsu.go.kr/main/part/clean/house.asp'): {'department': '청소행정과 자원순환',
                                                                          'phone': '032-749-7852',
                                                                          'record_origin': '기존 DB 페이지 기록'},
 ('인천광역시', '옹진군', 'https://www.ongjin.go.kr/open_content/main/environment/cleaning/excretion.jsp'): {'department': '환경위생과 '
                                                                                                                   '청소행정',
                                                                                                     'phone': '032-899-2625',
                                                                                                     'record_origin': '기존 '
                                                                                                                      'DB '
                                                                                                                      '페이지 '
                                                                                                                      '기록'},
 ('인천광역시', '제물포구', 'https://www.jemulpo.go.kr/main/area/clean/waste_living.jsp'): {'department': '자원순환과 청소행정팀',
                                                                                   'phone': '032-770-6480',
                                                                                   'record_origin': '기존 DB 페이지 '
                                                                                                    '기록'},
 ('전남광주통합특별시', '광양시', 'https://gwangyang.go.kr/menu.es?mid=a11205090101'): {'department': '자원순환과',
                                                                            'phone': '061-797-3336',
                                                                            'record_origin': '기존 DB 페이지 기록'},
 ('전남광주통합특별시', '나주시', 'https://www.naju.go.kr/www/field_info/environment/waste_new'): {'department': '도시미화과 청소행정',
                                                                                       'phone': '061-339-8944',
                                                                                       'record_origin': '기존 DB '
                                                                                                        '페이지 기록'},
 ('전남광주통합특별시', '남구', 'https://www.namgu.gwangju.kr/menu.es?mid=a10501050000'): {'department': '환경관리과',
                                                                                'phone': '062-607-3631',
                                                                                'record_origin': '기존 DB 페이지 기록'},
 ('전남광주통합특별시', '동구', 'https://www.donggu.kr/menu.es?mid=a10408010100'): {'phone': '062-608-2502',
                                                                         'record_origin': '기존 DB 페이지 기록'},
 ('전남광주통합특별시', '북구', 'https://bukgu.gwangju.kr/menu.es?mid=a10406020300'): {'department': '청소행정과',
                                                                            'phone': '062-410-6509',
                                                                            'record_origin': '기존 DB 페이지 기록'},
 ('전남광주통합특별시', '서구', 'https://www.seogu.gwangju.kr/menu.es?mid=a10308010100'): {'department': '자원순환과 청소관리',
                                                                                'phone': '062-360-7286',
                                                                                'record_origin': '기존 DB 페이지 기록'},
 ('전남광주통합특별시', '완도군', 'https://www.wando.go.kr/wando/sub.cs?m=548'): {'department': '환경수질과',
                                                                      'phone': '061-550-5787',
                                                                      'record_origin': '기존 DB 페이지 기록'},
 ('전남광주통합특별시', '화순군', 'https://www.hwasun.go.kr/contents.do?S=S01&M=060804010000'): {'department': '환경과',
                                                                                     'phone': '061-379-3602',
                                                                                     'record_origin': '기존 DB 페이지 '
                                                                                                      '기록'},
 ('전북특별자치도', '군산시', 'https://www.gunsan.go.kr/main/m250'): {'department': '자원순환과 청소행정계',
                                                            'phone': '063-454-3456',
                                                            'record_origin': '기존 DB 페이지 기록'},
 ('전북특별자치도', '김제시', 'https://www.gimje.go.kr/index.gimje?menuCd=DOM_000000106002003000'): {'department': '자원순환과',
                                                                                           'phone': '063-540-3543',
                                                                                           'record_origin': '기존 '
                                                                                                            'DB '
                                                                                                            '페이지 '
                                                                                                            '기록'},
 ('전북특별자치도', '남원시', 'https://www.namwon.go.kr/depart/index.do?menuUid=ff8080818ec227cc018ecb0d1538029f'): {'department': '환경과 '
                                                                                                                         '청소팀',
                                                                                                           'phone': '063-620-6243',
                                                                                                           'record_origin': '기존 '
                                                                                                                            'DB '
                                                                                                                            '페이지 '
                                                                                                                            '기록'},
 ('전북특별자치도', '부안군', 'https://www.buan.go.kr/index.buan?menuCd=DOM_000000104008009000'): {'department': '환경사업소',
                                                                                         'phone': '063-580-3913',
                                                                                         'record_origin': '기존 DB '
                                                                                                          '페이지 '
                                                                                                          '기록'},
 ('전북특별자치도', '순창군', 'https://www.sunchang.go.kr/index.do?menuUid=ff8080819a2f0e3b019ac95a4ae54b8f'): {'department': '환경위생과 '
                                                                                                                    '자원순환팀',
                                                                                                      'phone': '063-650-1725',
                                                                                                      'record_origin': '기존 '
                                                                                                                       'DB '
                                                                                                                       '페이지 '
                                                                                                                       '기록'},
 ('전북특별자치도', '장수군', 'https://www.jangsu.go.kr/index.jangsu?menuCd=DOM_000000106009000000'): {'department': '환경과',
                                                                                             'phone': '063-350-2531',
                                                                                             'record_origin': '기존 '
                                                                                                              'DB '
                                                                                                              '페이지 '
                                                                                                              '기록'},
 ('전북특별자치도', '정읍시', 'https://www.jeongeup.go.kr/index.jeongeup?menuCd=DOM_000000103010005000'): {'department': '자원순환과 '
                                                                                                               '청소행정팀',
                                                                                                 'phone': '063-539-8146',
                                                                                                 'record_origin': '기존 '
                                                                                                                  'DB '
                                                                                                                  '페이지 '
                                                                                                                  '기록'},
 ('제주특별자치도', '서귀포시', 'https://www.seogwipo.go.kr/recycle/index.htm'): {'department': '생활환경과',
                                                                       'record_origin': '기존 DB 페이지 기록'},
 ('충청남도', '공주시', 'https://www.gongju.go.kr/kr/sub06_08_06_01.do'): {'department': '자원순환과',
                                                                    'phone': '041-840-8614',
                                                                    'record_origin': '기존 DB 페이지 기록'},
 ('충청남도', '금산군', 'https://www.geumsan.go.kr/kr/html/sub05/05050601.html'): {'department': '환경위생과 청소행정팀',
                                                                            'phone': '041-750-2502',
                                                                            'record_origin': '기존 DB 페이지 기록'},
 ('충청남도', '논산시', 'https://nonsan.go.kr/kor/html/sub05/05081101.html'): {'department': '자원순환과 생활폐기물팀',
                                                                        'phone': '041-746-5535',
                                                                        'record_origin': '기존 DB 페이지 기록'},
 ('충청남도', '보령시', 'https://www.brcn.go.kr/kor/sub05_07_08.do'): {'department': '자원순환과',
                                                                'phone': '041-930-3692',
                                                                'record_origin': '기존 DB 페이지 기록'},
 ('충청남도', '서천군', 'https://www.seocheon.go.kr/kor/sub06_09_02_02.do'): {'department': '청소행정팀',
                                                                       'phone': '041-950-4095',
                                                                       'record_origin': '기존 DB 페이지 기록'},
 ('충청남도', '아산시', 'https://www.asan.go.kr/main/cms/?no=293'): {'department': '자원순환과',
                                                              'phone': '041-540-2756',
                                                              'record_origin': '기존 DB 페이지 기록'},
 ('충청남도', '예산군', 'https://www.yesan.go.kr/kor/sub06_10_06.do'): {'department': '청소행정팀',
                                                                 'phone': '041-339-7524',
                                                                 'record_origin': '기존 DB 페이지 기록'},
 ('충청남도', '청양군', 'https://www.cheongyang.go.kr/kor/sub06_04_07.do'): {'department': '환경과',
                                                                      'phone': '041-940-2254',
                                                                      'record_origin': '기존 DB 페이지 기록'},
 ('충청남도', '태안군', 'https://www.taean.go.kr/life/sub04_08.do'): {'department': '자원재활용',
                                                               'phone': '041-670-5894',
                                                               'record_origin': '기존 DB 페이지 기록'},
 ('충청남도', '홍성군', 'https://www.hongseong.go.kr/kor/sub05_090204.do'): {'department': '환경과',
                                                                      'phone': '041-630-1350',
                                                                      'record_origin': '기존 DB 페이지 기록'},
 ('충청북도', '단양군', 'https://www.danyang.go.kr/dy21/856'): {},
 ('충청북도', '증평군', 'https://www.jp.go.kr/kor/sub05_07_01.do'): {'department': '환경위생과 자원순환팀',
                                                              'phone': '043-835-3642',
                                                              'record_origin': '기존 DB 페이지 기록'}}
DEPARTMENT_SUPPLEMENT = {('경기도', '화성시', 'https://www.hscity.go.kr/www/partInfo/trnsportEnvrn/trashProcessInfo.jsp'): '환경국 자원순환과',
 ('서울특별시', '성동구', 'https://www.sd.go.kr/main/contents.do?key=1674&'): '청소행정과',
 ('서울특별시', '영등포구', 'https://www.ydp.go.kr/www/contents.do?key=2733&'): '청소과',
 ('인천광역시', '미추홀구', 'https://www.michuhol.go.kr/main/content.do?sq=443'): '자원순환과',
 ('전북특별자치도', '진안군', 'https://www.jinan.go.kr/index.jinan?menuCd=DOM_000000109003007003'): '안전환경국 환경과 자원순환팀',
 ('충청남도', '서산시', 'https://www.seosan.go.kr/www/contents.do?key=1566'): '자원순환과'}
REGIONAL_CONTACT = {('강원특별자치도', '삼척시'): {'department': '환경과',
                      'phone': '033-570-3336~8',
                      'source_url': 'https://www.samcheok.go.kr/specialty/00469/03294.web'},
 ('강원특별자치도', '양양군'): {'department': '환경과 자원순환',
                      'phone': '033-670-2186',
                      'source_url': 'https://www.yangyang.go.kr/gw/portal/yyc_partinfo_envi_recy'},
 ('강원특별자치도', '정선군'): {'department': '환경과',
                      'phone': '033-560-2339',
                      'source_url': 'https://www.jeongseon.go.kr/portal/partinfo/environment_forest/waste/separationguide'},
 ('강원특별자치도', '횡성군'): {'department': '환경자원사업소 자원순환팀',
                      'phone': '033-340-5932',
                      'source_url': 'https://www.hsg.go.kr/www/contents.do?key=1310'},
 ('경기도', '가평군'): {'department': '환경미화팀',
                  'phone': '031-580-2552',
                  'source_url': 'http://www.gp.go.kr/portal/contents.do?key=676'},
 ('경기도', '고양시'): {'department': '자원순환과 자원재활용팀',
                  'phone': '031-8075-2708',
                  'source_url': 'https://www.goyang.go.kr/www/www03/www03_3/www03_3_2/www03_3_2_tab1.jsp'},
 ('경기도', '과천시'): {'department': '자원위생과',
                  'phone': '02-3677-2251',
                  'source_url': 'https://www.gccity.go.kr/dept/contents.do?mId=0604030100'},
 ('경기도', '광명시'): {'department': '탄소중립과 기후의병지원센터',
                  'phone': '02-2680-0963',
                  'source_url': 'https://www.gm.go.kr/pt/partInfo/en/cleaning/lfgarbage/PTMN217.jsp'},
 ('경기도', '광주시'): {'department': '자원순환과',
                  'phone': '031-760-4687',
                  'source_url': 'https://www.gjcity.go.kr/depart/contents.do?mId=0901010100'},
 ('경기도', '성남시'): {'department': '자원순환과 자원재활용팀',
                  'phone': '031-729-3202',
                  'source_url': 'https://recycle.seongnam.go.kr/guide/copyright'},
 ('경기도', '수원시'): {'department': '청소자원과',
                  'phone': '031-5191-3249',
                  'source_url': 'https://ksun.suwon.go.kr/submain_view.asp?MenuID=sub04040404'},
 ('경기도', '시흥시'): {'department': '자원순환과',
                  'phone': '031-310-3105',
                  'source_url': 'https://www.siheung.go.kr/portal/contents.do?mId=0703010100'},
 ('경기도', '여주시'): {'department': '자원순환과',
                  'phone': '031-887-2686',
                  'source_url': 'https://www.yeoju.go.kr/www/contents.do?key=565'},
 ('경기도', '연천군'): {'department': '환경보호과 청소행정담당',
                  'phone': '031-839-2253',
                  'source_url': 'https://www.15990903.or.kr/portal/cnts/selectContents.do?cntnts_id=A1000005'},
 ('경기도', '의왕시'): {'department': '자원관리과 청소행정팀',
                  'phone': '031-345-2844',
                  'source_url': 'http://www.uiwang.go.kr/UWKORENV0312'},
 ('경상남도', '거제시'): {'department': '환경녹지국 자원순환과 청소행정팀',
                   'phone': '055-639-4811',
                   'source_url': 'https://www.geoje.go.kr/index.geoje?menuCd=DOM_000008906012001011&cpath='},
 ('경상남도', '거창군'): {'department': '환경과 자원순환담당',
                   'phone': '055-940-3503',
                   'source_url': 'https://www.geochang.go.kr/00608/00749/00769.web'},
 ('경상남도', '남해군'): {'department': '환경과 자원순환팀',
                   'phone': '055-860-3261',
                   'source_url': 'https://www.namhae.go.kr/depart/Index.do?c=DE0702010000'},
 ('경상남도', '밀양시'): {'department': '환경관리과 청소행정담당',
                   'phone': '055-359-5324',
                   'source_url': 'https://www.miryang.go.kr/web/index.do?mnNo=50201010000'},
 ('경상남도', '사천시'): {'department': '환경사업소 청소팀',
                   'phone': '055-831-5610',
                   'source_url': 'https://www.sacheon.go.kr/life/00330/01776.web'},
 ('경상남도', '창녕군'): {'department': '환경위생과 자원순환팀',
                   'phone': '055-530-1621',
                   'source_url': 'https://www.cng.go.kr/00599/01290/01292.web'},
 ('경상남도', '하동군'): {'department': '환경보호과 자원순환담당',
                   'phone': '055-880-2581',
                   'source_url': 'https://www.hadong.go.kr/specialty/00219/00474.web'},
 ('경상남도', '함안군'): {'department': '환경과 자원담당',
                   'phone': '055-580-2411',
                   'source_url': 'https://www.haman.go.kr/01651/01653/01709.web'},
 ('경상남도', '함양군'): {'department': '환경정책과 자원순환담당',
                   'phone': '055-960-6130',
                   'source_url': 'https://www.hygn.go.kr/01666/01933/01965.web'},
 ('경상남도', '합천군'): {'department': '환경위생과 자원순환담당',
                   'phone': '055-930-3304',
                   'source_url': 'https://www.hc.go.kr/05754/06019/06039.web'},
 ('경상북도', '경주시'): {'department': '자원순환과',
                   'phone': '054-779-6692',
                   'source_url': 'https://www.gyeongju.go.kr/area/page.do?mnu_uid=4506&'},
 ('경상북도', '구미시'): {'department': '자원순환과',
                   'phone': '054-480-5206',
                   'source_url': 'https://www.gumi.go.kr/life/contents.do?mid=0401060000'},
 ('경상북도', '김천시'): {'department': '자원순환과',
                   'phone': '054-420-6194',
                   'source_url': 'https://www.gc.go.kr/portal/contents.do?mId=1414030000'},
 ('경상북도', '봉화군'): {'department': '녹색환경과 자원순환팀',
                   'phone': '054-679-6411',
                   'source_url': 'https://www.bonghwa.go.kr/depart/contents.do?mid=0803000000'},
 ('경상북도', '상주시'): {'department': '환경관리과',
                   'phone': '054-537-7366',
                   'source_url': 'https://www.sangju.go.kr/civil/page/16450/11064.tc'},
 ('경상북도', '성주군'): {'department': '자원순환사업소 자원순환팀',
                   'phone': '054-930-6193, 6194',
                   'source_url': 'https://www.sj.go.kr/page.do?mnu_uid=3952&'},
 ('경상북도', '안동시'): {'department': '자원순환과',
                   'phone': '054-840-5289',
                   'source_url': 'https://www.andong.go.kr/portal/contents.do?mId=0607030000'},
 ('경상북도', '영덕군'): {'department': '환경위생과', 'phone': '054-730-6194', 'source_url': 'https://www.yd.go.kr/?p=604'},
 ('경상북도', '영양군'): {'department': '경제건설국 환경보전과 환경미화팀',
                   'phone': '054-680-6521',
                   'source_url': 'https://www.yyg.go.kr/www/welfare/life_info/waste_discharge'},
 ('경상북도', '영천시'): {'department': '자원순환과 청소행정팀',
                   'phone': '054-330-6193',
                   'source_url': 'https://www.yc.go.kr/depart/contents.do?mId=0505010000'},
 ('경상북도', '예천군'): {'department': '환경관리과 폐기물관리팀',
                   'phone': '054-650-6193',
                   'source_url': 'https://www.ycg.kr/open.content/ko/section/environment/environment/'},
 ('경상북도', '울릉군'): {'department': '환경위생과 환경미화팀',
                   'phone': '054-790-6186',
                   'source_url': 'https://www.ulleung.go.kr/ko/page.do?mnu_uid=1580&'},
 ('경상북도', '의성군'): {'department': '환경축산과',
                   'phone': '054-830-6571',
                   'source_url': 'https://www.usc.go.kr/ko/page.do?mnu_uid=565&'},
 ('경상북도', '청도군'): {'department': '환경산림과 자원순환팀',
                   'phone': '054-370-2193',
                   'source_url': 'https://www.cheongdo.go.kr/environmental/contents.do?mid=0201000000'},
 ('경상북도', '청송군'): {'department': '환경관리과',
                   'phone': '054-870-6185',
                   'source_url': 'https://www.cs.go.kr/specialty/00003172/00003282.web'},
 ('경상북도', '칠곡군'): {'department': '환경관리과',
                   'phone': '054-979-6722',
                   'source_url': 'https://www.chilgok.go.kr/portal/contents.do?mId=1108010100'},
 ('대구광역시', '군위군'): {'department': '환경과',
                    'phone': '054-380-7947',
                    'source_url': 'https://www.gunwi.go.kr/ko/page.do?mnu_uid=223&'},
 ('대구광역시', '남구'): {'department': '녹색환경과',
                   'phone': '053-664-2722',
                   'source_url': 'https://nam.daegu.kr/index.do?menu_id=00000777'},
 ('대구광역시', '동구'): {'department': '청소자원과',
                   'phone': '053-662-2715',
                   'source_url': 'https://dong.daegu.kr/portal/contents.do?mid=0405130000'},
 ('대구광역시', '북구'): {'department': '자원순환과',
                   'phone': '053-665-2498, 2585',
                   'source_url': 'https://www.buk.daegu.kr/index.do?menu_id=00001791'},
 ('대구광역시', '서구'): {'department': '생활환경과',
                   'phone': '053-663-2723',
                   'source_url': 'https://www.dgs.go.kr/portal/contents.do?mid=0207090000'},
 ('대전광역시', '서구'): {'department': '자원순환과',
                   'phone': '042-288-3575',
                   'source_url': 'https://www.seogu.go.kr/kor/sub06_11_01_01.do'},
 ('대전광역시', '유성구'): {'department': '자원순환과 자원순환팀',
                    'phone': '042-611-2356',
                    'source_url': 'https://www.yuseong.go.kr/kor/sub07_11_03_01.do'},
 ('대전광역시', '중구'): {'department': '기후환경과',
                   'phone': '042-606-7296',
                   'source_url': 'https://www.djjunggu.go.kr/kr/sub06_05_09_01.do'},
 ('부산광역시', '강서구'): {'department': '자원순환과',
                    'phone': '051-970-4435',
                    'source_url': 'https://www.bsgangseo.go.kr/portal/contents.do?mid=0304010100'},
 ('부산광역시', '금정구'): {'department': '자원순환과',
                    'phone': '051-519-4432',
                    'source_url': 'https://www.geumjeong.go.kr/index.geumj?menuCd=DOM_000000133007000000'},
 ('부산광역시', '기장군'): {'department': '문화환경국 청소자원과',
                    'phone': '051-709-4435',
                    'source_url': 'https://www.gijang.go.kr/index.gijang?menuCd=DOM_000000104006001000'},
 ('부산광역시', '동래구'): {'department': '자원순환과',
                    'phone': '051-550-4451',
                    'source_url': 'https://www.dongnae.go.kr/index.dongnae?menuCd=DOM_000000105009001004'},
 ('부산광역시', '부산진구'): {'department': '문화경제국 자원순환과',
                     'phone': '051-605-4455',
                     'source_url': 'https://www.busanjin.go.kr/index.busanjin?menuCd=DOM_000000105006002003'},
 ('부산광역시', '북구'): {'department': '자원순환과',
                   'phone': '051-309-4434',
                   'source_url': 'https://www.bsbukgu.go.kr/index.bsbukgu?menuCd=DOM_000000103005001003&cpath='},
 ('부산광역시', '사상구'): {'department': '청소행정과',
                    'phone': '051-310-4332',
                    'source_url': 'https://www.sasang.go.kr/index.sasang?menuCd=DOM_000000110001001000'},
 ('부산광역시', '사하구'): {'department': '자원순환과',
                    'phone': '051-220-4432',
                    'source_url': 'https://www.saha.go.kr/portal/contents.do?mId=0405050000'},
 ('부산광역시', '서구'): {'department': '청소행정과',
                   'phone': '051-240-4432',
                   'source_url': 'https://www.bsseogu.go.kr/index.bsseogu?menuCd=DOM_000000102004002006&cpath='},
 ('부산광역시', '수영구'): {'department': '자원순환과',
                    'phone': '051-610-4451',
                    'source_url': 'https://www.suyeong.go.kr/index.suyeong?menuCd=DOM_000000205003000000'},
 ('부산광역시', '연제구'): {'department': '자원순환과',
                    'phone': '051-665-4432',
                    'source_url': 'https://www.yeonje.go.kr/portal/contents.do?mId=0602020100'},
 ('부산광역시', '영도구'): {'department': '청소행정과',
                    'phone': '051-419-4432',
                    'source_url': 'https://www.yeongdo.go.kr/00672/01898/00863.web'},
 ('부산광역시', '중구'): {'department': '자원순환과',
                   'phone': '051-600-4452',
                   'source_url': 'https://www.bsjunggu.go.kr/index.junggu?menuCd=DOM_000000109001001009'},
 ('부산광역시', '해운대구'): {'department': '자원순환과',
                     'phone': '051-749-4455',
                     'source_url': 'https://www.haeundae.go.kr/index.do?menuCd=DOM_000000102014004000'},
 ('서울특별시', '강동구'): {'department': '청소행정과 도시청결팀',
                    'phone': '02-3425-5870',
                    'source_url': 'https://www.gangdong.go.kr/web/newportal/contents/gdp_005_004_010_001'},
 ('서울특별시', '강서구'): {'department': '자원순환과',
                    'phone': '02-2600-4242',
                    'source_url': 'https://www.gangseo.seoul.kr/env/env010101'},
 ('서울특별시', '관악구'): {'department': '청소행정과',
                    'phone': '02-879-6211',
                    'source_url': 'https://www.gwanak.go.kr/site/gwanak/07/10703010100002016051206.jsp'},
 ('서울특별시', '구로구'): {'department': '청소행정과',
                    'phone': '02-860-2899',
                    'source_url': 'https://www.guro.go.kr/www/contents.do?key=2694&'},
 ('서울특별시', '금천구'): {'department': '청소행정과',
                    'phone': '02-2627-1472',
                    'source_url': 'https://www.geumcheon.go.kr/portal/contents.do?key=812'},
 ('서울특별시', '노원구'): {'department': '자원순환과',
                    'phone': '02-2116-3812',
                    'source_url': 'https://www.nowon.kr/www/info/info5/minwon4_03/minwon4_03_04.jsp'},
 ('서울특별시', '도봉구'): {'department': '자원순환과',
                    'phone': '02-2091-3266',
                    'source_url': 'https://www.dobong.go.kr/subsite/waste/Contents.asp?code=10007358'},
 ('서울특별시', '동대문구'): {'department': '청소행정과 자원순환팀',
                     'phone': '02-2127-4379',
                     'source_url': 'https://www.ddm.go.kr/www/contents.do?key=860'},
 ('서울특별시', '동작구'): {'department': '청소행정과 청소행정팀',
                    'phone': '02-820-1325',
                    'source_url': 'https://www.dongjak.go.kr/portal/main/contents.do?menuNo=200589'},
 ('서울특별시', '서대문구'): {'department': '청소행정과(청소작업팀)',
                     'phone': '02-330-1376',
                     'source_url': 'https://www.sdm.go.kr/civil/print/waste/procedures.do'},
 ('서울특별시', '송파구'): {'department': '자원활용과 재활용팀',
                    'phone': '02-2147-6377~6379',
                    'source_url': 'https://www.songpa.go.kr/www/contents.do?key=3153&'},
 ('서울특별시', '양천구'): {'department': '청소행정과',
                    'phone': '02-2620-3420',
                    'source_url': 'https://www.yangcheon.go.kr/site/yangcheon/ex/bbs/List.do?cbIdx=279'},
 ('서울특별시', '용산구'): {'department': '청소행정과',
                    'phone': '02-2199-7300',
                    'source_url': 'https://www.yongsan.go.kr/portal/main/contents.do?menuNo=200680'},
 ('서울특별시', '은평구'): {'department': '자원순환과 청소행정팀',
                    'phone': '02-351-7562~7566',
                    'source_url': 'https://www.ep.go.kr/www/contents.do?key=1239'},
 ('서울특별시', '종로구'): {'department': '청소행정과',
                    'phone': '02-2148-2394',
                    'source_url': 'https://www.jongno.go.kr/Main.do?menuId=1365&menuNo=1365'},
 ('울산광역시', '북구'): {'department': '자원순환과',
                   'phone': '052-241-7804',
                   'source_url': 'https://www.bukgu.ulsan.kr/lay1/S1T192C208/contents.do'},
 ('울산광역시', '울주군'): {'department': '자원위생과',
                    'phone': '052-204-2172',
                    'source_url': 'https://www.ulju.ulsan.kr/ulju/contents.do?mId=0505010100'},
 ('인천광역시', '강화군'): {'department': '환경위생과 청소행정팀',
                    'phone': '032-930-3058',
                    'source_url': 'https://www.ganghwa.go.kr/main/part/clean/detritus.jsp'},
 ('인천광역시', '검단구'): {'department': '자원순환과 자원순환팀',
                    'phone': '032-726-6930',
                    'source_url': 'https://www.geomdan.go.kr/clinic/bbs/bbsMsgDetail.do?bcd=health_news&msg_seq=2923&pgno=1'},
 ('인천광역시', '계양구'): {'department': '청소행정과 재활용팀',
                    'phone': '032-450-5451',
                    'source_url': 'https://council.gyeyang.go.kr/viewer/minutes/7348.do'},
 ('인천광역시', '남동구'): {'department': '청소행정과',
                    'phone': '032-453-2550',
                    'source_url': 'https://biz.namdong.go.kr/bbs/bbsMsgDetail.do?bcd=dong_notice&msg_seq=2030&pgno=3249'},
 ('인천광역시', '부평구'): {'department': '자원순환과 재활용팀',
                    'phone': '032-509-6630',
                    'source_url': 'https://www.icbp.go.kr/main/life/clean/disposables_workplaces.jsp'},
 ('인천광역시', '서해구'): {'department': '자원순환과 자원순환팀',
                    'phone': '032-560-4390',
                    'source_url': 'https://www.seohae.go.kr/open_content/main/part/clean/detritus.jsp'},
 ('인천광역시', '연수구'): {'department': '청소행정과 자원순환',
                    'phone': '032-749-7852',
                    'source_url': 'https://www.yeonsu.go.kr/main/part/clean/house.asp'},
 ('인천광역시', '영종구'): {'department': '자원순환과 생활청소팀',
                    'phone': '032-760-7400',
                    'source_url': 'https://www.data.go.kr/data/15074630/fileData.do'},
 ('인천광역시', '옹진군'): {'department': '환경위생과 청소행정',
                    'phone': '032-899-2625',
                    'source_url': 'https://www.ongjin.go.kr/open_content/main/environment/cleaning/excretion.jsp'},
 ('인천광역시', '제물포구'): {'department': '자원순환과 청소행정팀',
                     'phone': '032-770-6480',
                     'source_url': 'https://www.jemulpo.go.kr/main/area/clean/waste_living.jsp'},
 ('전남광주통합특별시', '곡성군'): {'department': '환경과 환경자원',
                        'phone': '061-360-8522',
                        'source_url': 'https://www.gokseong.go.kr/kr/subPage.do?menuNo=103004002001'},
 ('전남광주통합특별시', '광양시'): {'department': '자원순환과',
                        'phone': '061-797-3336',
                        'source_url': 'https://gwangyang.go.kr/menu.es?mid=a11205090101'},
 ('전남광주통합특별시', '나주시'): {'department': '도시미화과 청소행정',
                        'phone': '061-339-8944',
                        'source_url': 'https://www.naju.go.kr/www/field_info/environment/waste_new'},
 ('전남광주통합특별시', '남구'): {'department': '환경관리과',
                       'phone': '062-607-3631',
                       'source_url': 'https://www.namgu.gwangju.kr/menu.es?mid=a10501050000'},
 ('전남광주통합특별시', '목포시'): {'department': '자원순환과 자원재활용팀',
                        'phone': '061-270-3656',
                        'source_url': 'https://www.mokpo.go.kr/www/life_welfare/environmental_info/disposal_behavior'},
 ('전남광주통합특별시', '북구'): {'department': '청소행정과',
                       'phone': '062-410-6509',
                       'source_url': 'https://bukgu.gwangju.kr/menu.es?mid=a10406020300'},
 ('전남광주통합특별시', '서구'): {'department': '자원순환과 청소관리',
                       'phone': '062-360-7286',
                       'source_url': 'https://www.seogu.gwangju.kr/menu.es?mid=a10308010100'},
 ('전남광주통합특별시', '순천시'): {'department': '청소자원과',
                        'phone': '061-749-6218',
                        'source_url': 'https://www.suncheon.go.kr/kr/life/0002/0003/'},
 ('전남광주통합특별시', '완도군'): {'department': '환경수질과',
                        'phone': '061-550-5787',
                        'source_url': 'https://www.wando.go.kr/wando/sub.cs?m=548'},
 ('전남광주통합특별시', '화순군'): {'department': '환경과',
                        'phone': '061-379-3602',
                        'source_url': 'https://www.hwasun.go.kr/contents.do?S=S01&M=060804010000'},
 ('전북특별자치도', '군산시'): {'department': '자원순환과 청소행정계',
                      'phone': '063-454-3456',
                      'source_url': 'https://www.gunsan.go.kr/main/m250'},
 ('전북특별자치도', '김제시'): {'department': '자원순환과',
                      'phone': '063-540-3543',
                      'source_url': 'https://www.gimje.go.kr/index.gimje?menuCd=DOM_000000106002003000'},
 ('전북특별자치도', '남원시'): {'department': '환경과 청소팀',
                      'phone': '063-620-6243',
                      'source_url': 'https://www.namwon.go.kr/depart/index.do?menuUid=ff8080818ec227cc018ecb0d1538029f'},
 ('전북특별자치도', '부안군'): {'department': '환경사업소',
                      'phone': '063-580-3913',
                      'source_url': 'https://www.buan.go.kr/index.buan?menuCd=DOM_000000104008009000'},
 ('전북특별자치도', '순창군'): {'department': '환경위생과 자원순환팀',
                      'phone': '063-650-1725',
                      'source_url': 'https://www.sunchang.go.kr/index.do?menuUid=ff8080819a2f0e3b019ac95a4ae54b8f'},
 ('전북특별자치도', '장수군'): {'department': '환경과',
                      'phone': '063-350-2531',
                      'source_url': 'https://www.jangsu.go.kr/index.jangsu?menuCd=DOM_000000106009000000'},
 ('전북특별자치도', '정읍시'): {'department': '자원순환과 청소행정팀',
                      'phone': '063-539-8146',
                      'source_url': 'https://www.jeongeup.go.kr/index.jeongeup?menuCd=DOM_000000103010005000'},
 ('충청남도', '공주시'): {'department': '자원순환과',
                   'phone': '041-840-8614',
                   'source_url': 'https://www.gongju.go.kr/kr/sub06_08_06_01.do'},
 ('충청남도', '금산군'): {'department': '환경위생과 청소행정팀',
                   'phone': '041-750-2502',
                   'source_url': 'https://www.geumsan.go.kr/kr/html/sub05/05050601.html'},
 ('충청남도', '논산시'): {'department': '자원순환과 생활폐기물팀',
                   'phone': '041-746-5535',
                   'source_url': 'https://nonsan.go.kr/kor/html/sub05/05081101.html'},
 ('충청남도', '보령시'): {'department': '자원순환과',
                   'phone': '041-930-3692',
                   'source_url': 'https://www.brcn.go.kr/kor/sub05_07_08.do'},
 ('충청남도', '서산시'): {'department': '자원순환과',
                   'phone': '041-660-2050',
                   'source_url': 'https://www.seosan.go.kr/www/contents.do?key=1568'},
 ('충청남도', '서천군'): {'department': '청소행정팀',
                   'phone': '041-950-4095',
                   'source_url': 'https://www.seocheon.go.kr/kor/sub06_09_02_02.do'},
 ('충청남도', '아산시'): {'department': '자원순환과',
                   'phone': '041-540-2756',
                   'source_url': 'https://www.asan.go.kr/main/cms/?no=293'},
 ('충청남도', '예산군'): {'department': '청소행정팀',
                   'phone': '041-339-7524',
                   'source_url': 'https://www.yesan.go.kr/kor/sub06_10_06.do'},
 ('충청남도', '청양군'): {'department': '환경과',
                   'phone': '041-940-2254',
                   'source_url': 'https://www.cheongyang.go.kr/kor/sub06_04_07.do'},
 ('충청남도', '태안군'): {'department': '자원재활용',
                   'phone': '041-670-5894',
                   'source_url': 'https://www.taean.go.kr/life/sub04_08.do'},
 ('충청남도', '홍성군'): {'department': '환경과',
                   'phone': '041-630-1350',
                   'source_url': 'https://www.hongseong.go.kr/kor/sub05_090204.do'},
 ('충청북도', '단양군'): {'department': '환경과', 'phone': '043-420-2684', 'source_url': 'https://danyang.go.kr/dy21/856'},
 ('충청북도', '증평군'): {'department': '환경위생과 자원순환팀',
                   'phone': '043-835-3642',
                   'source_url': 'https://www.jp.go.kr/kor/sub05_07_01.do'}}

# Source metadata is tied to the exact displayed URL, never another page.
SEOUL_CONTACT_20261201 = {('서울특별시', '강남구'): {'department': '자원순환과',
                    'phone': '02-3423-5988',
                    'source_url': 'https://www.gangnam.go.kr/board/waste/list.do?mid=ID02_011109'},
 ('서울특별시', '강북구'): {'department': '청소행정과',
                    'phone': '02-901-6767',
                    'source_url': 'https://gangbuk.go.kr/portal/main/contents.do?menuNo=200845'},
 ('서울특별시', '광진구'): {'department': '청소과 도시청결팀',
                    'phone': '02-450-7617',
                    'source_url': 'https://www.elis.go.kr/allalr/selectAlrBdtOne?alrNo=11215111218006&histNo=016&menuNm=main'},
 ('서울특별시', '마포구'): {'department': '청소행정과',
                    'phone': '02-3153-9203',
                    'source_url': 'https://www.law.go.kr/ordinInfoP.do?ordinSeq=2154035'},
 ('서울특별시', '서초구'): {'department': '청소행정과 재활용팀',
                    'phone': '02-2155-6741',
                    'source_url': 'https://www.seocho.go.kr/site/seocho/group/emp2020/DepartList.do?searchCdIdx=d00000026'},
 ('서울특별시', '성동구'): {'department': '청소행정과 자원순환팀',
                    'phone': '02-2286-5545',
                    'source_url': 'https://www.sd.go.kr/main/selectBbsNttView.do?bbsNo=183&integrDeptCode=30301910000&key=4729&nttNo=342475&nttShowPd=36&pageIndex=5&pageUnit=10'},
 ('서울특별시', '성북구'): {'department': '자원순환팀',
                    'phone': '02-2241-4411',
                    'source_url': 'https://www.sb.go.kr/www/selectEmployeeWebList2.do?deptCode=30702850000&key=6005'},
 ('서울특별시', '영등포구'): {'department': '청소과 자원재활용팀',
                     'phone': '02-2670-3486',
                     'source_url': 'https://smartclean.ydp.go.kr/online/bulky/guide'},
 ('서울특별시', '중구'): {'department': '청소행정과 재활용관리팀',
                   'phone': '02-3396-5462',
                   'source_url': 'https://www.junggu.seoul.kr/content.do?cmsid=14189'},
 ('서울특별시', '중랑구'): {'department': '청소행정과',
                    'phone': '02-2094-1947',
                    'source_url': 'https://pf.kakao.com/_aeEKj/109067290'}}


# 이전 지역별 조사 기록 (실시간 재검증 자료 아님). 대표번호는 별도 표시.
FINAL_CONTACTS = {('강원특별자치도', '강릉시'): {'department': '자원순환과', 'phone': '033-640-4114', 'phone_kind': '대표'},
 ('강원특별자치도', '고성군'): {'department': '환경과', 'phone': '033-680-3980', 'phone_kind': '기존 조사 연락처'},
 ('강원특별자치도', '동해시'): {'department': '환경과', 'phone': '033-530-2371', 'phone_kind': '기존 조사 연락처'},
 ('강원특별자치도', '속초시'): {'department': '친환경과', 'phone': '033-639-2744', 'phone_kind': '기존 조사 연락처'},
 ('강원특별자치도', '양구군'): {'department': '행정복지국 환경과', 'phone': '033-481-2191', 'phone_kind': '대표'},
 ('강원특별자치도', '영월군'): {'department': '환경위생과 생활환경', 'phone': '033-370-2335', 'phone_kind': '기존 조사 연락처'},
 ('강원특별자치도', '원주시'): {'department': '자원순환과', 'phone': '033-737-3115', 'phone_kind': '기존 조사 연락처'},
 ('강원특별자치도', '인제군'): {'department': '환경보호과 환경자원', 'phone': '033-460-4460', 'phone_kind': '기존 조사 연락처'},
 ('강원특별자치도', '철원군'): {'department': '환경정책과', 'phone': '033-450-5114', 'phone_kind': '대표'},
 ('강원특별자치도', '춘천시'): {'department': '자원순환과', 'phone': '033-250-3133', 'phone_kind': '기존 조사 연락처'},
 ('강원특별자치도', '태백시'): {'department': '환경과 생활환경팀', 'phone': '033-550-2063', 'phone_kind': '기존 조사 연락처'},
 ('강원특별자치도', '평창군'): {'department': '환경과', 'phone': '033-330-2059', 'phone_kind': '기존 조사 연락처'},
 ('강원특별자치도', '홍천군'): {'department': '환경과 청소행정팀', 'phone': '033-430-2632', 'phone_kind': '기존 조사 연락처'},
 ('강원특별자치도', '화천군'): {'department': '기후환경과', 'phone': '033-440-2326', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '구리시'): {'department': '자원순환과', 'phone': '031-550-2252', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '군포시'): {'department': '위생자원과', 'phone': '031-390-0252', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '김포시'): {'department': '자원순환과 자원재활용팀', 'phone': '031-980-2773', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '부천시'): {'department': '자원순환과 재활용팀', 'phone': '032-625-3191', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '안산시'): {'department': '자원순환과', 'phone': '031-481-3537', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '안성시'): {'department': '자원순환과 자원재활용팀', 'phone': '031-678-2662', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '안양시'): {'department': '자원순환과', 'phone': '031-8045-5753', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '양주시'): {'department': '청소행정과', 'phone': '031-8082-6904', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '양평군'): {'department': '청소과 자원재활용팀', 'phone': '031-770-3405', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '오산시'): {'department': '자원순환과', 'phone': '031-8036-6721', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '용인시'): {'department': '자원순환과', 'phone': '031-6193-2693', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '의정부시'): {'department': '자원순환과', 'phone': '031-828-2822', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '이천시'): {'department': '자원순환과 재활용팀', 'phone': '031-644-2603', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '파주시'): {'department': '청소행정팀', 'phone': '031-940-4731', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '평택시'): {'department': '자원순환과', 'phone': '031-8024-3714', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '포천시'): {'department': '기후환경과', 'phone': '031-538-2251', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '하남시'): {'department': '자원순환과 자원행정팀', 'phone': '031-790-6251', 'phone_kind': '기존 조사 연락처'},
 ('경기도', '화성시'): {'department': '자원순환과', 'phone': '031-5189-6817', 'phone_kind': '기존 조사 연락처'},
 ('경상남도', '고성군'): {'department': '문화환경국 환경과 자원순환담당', 'phone': '055-670-2114', 'phone_kind': '대표'},
 ('경상남도', '김해시'): {'department': '자원순환과 청소행정팀', 'phone': '055-330-3384', 'phone_kind': '기존 조사 연락처'},
 ('경상남도', '산청군'): {'department': '환경위생과 자원순환 담당', 'phone': '055-970-7161', 'phone_kind': '기존 조사 연락처'},
 ('경상남도', '양산시'): {'department': '자원순환과', 'phone': '055-392-2641', 'phone_kind': '기존 조사 연락처'},
 ('경상남도', '의령군'): {'department': '환경과 자원순환팀', 'phone': '055-570-2114', 'phone_kind': '대표'},
 ('경상남도', '진주시'): {'department': '자원순환과', 'phone': '055-749-8718', 'phone_kind': '기존 조사 연락처'},
 ('경상남도', '창원시'): {'department': '자원순환과 자원순환팀', 'phone': '055-225-3563', 'phone_kind': '기존 조사 연락처'},
 ('경상북도', '경산시'): {'department': '자원순환과', 'phone': '053-811-2231', 'phone_kind': '대표'},
 ('경상북도', '고령군'): {'department': '환경사업소', 'phone': '054-950-7052', 'phone_kind': '기존 조사 연락처'},
 ('경상북도', '문경시'): {'department': '환경보호과 자원순환팀', 'phone': '054-550-6192', 'phone_kind': '기존 조사 연락처'},
 ('경상북도', '영주시'): {'department': '폐기물관리팀', 'phone': '054-639-6114', 'phone_kind': '대표'},
 ('경상북도', '울진군'): {'department': '환경위생과 자원순환', 'phone': '054-789-6132', 'phone_kind': '기존 조사 연락처'},
 ('경상북도', '포항시'): {'department': '자원재활용팀', 'phone': '054-270-3195', 'phone_kind': '기존 조사 연락처'},
 ('대구광역시', '달성군'): {'department': '청소자원과', 'phone': '053-668-2734', 'phone_kind': '기존 조사 연락처'},
 ('대구광역시', '수성구'): {'department': '자원순환과', 'phone': '053-666-2724', 'phone_kind': '기존 조사 연락처'},
 ('대전광역시', '대덕구'): {'department': '자원농생명과', 'phone': '042-608-6825', 'phone_kind': '기존 조사 연락처'},
 ('부산광역시', '남구'): {'department': '자원순환과 재활용팀', 'phone': '051-607-4451~4454', 'phone_kind': '기존 조사 연락처'},
 ('부산광역시', '동구'): {'department': '환경청소위생과', 'phone': '051-440-4438', 'phone_kind': '기존 조사 연락처'},
 ('세종특별자치시', '세종시'): {'department': '자원순환과', 'phone': '044-300-4722', 'phone_kind': '기존 조사 연락처'},
 ('울산광역시', '남구'): {'department': '환경자원과', 'phone': '052-226-4823', 'phone_kind': '기존 조사 연락처'},
 ('울산광역시', '동구'): {'department': '자원순환과', 'phone': '052-209-3617', 'phone_kind': '기존 조사 연락처'},
 ('울산광역시', '중구'): {'department': '환경미화과', 'phone': '052-290-3770', 'phone_kind': '기존 조사 연락처'},
 ('인천광역시', '미추홀구'): {'department': '자원순환과', 'phone': '032-880-4366', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '강진군'): {'department': '복지환경국 환경과', 'phone': '061-430-3232', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '고흥군'): {'department': '환경산림과', 'phone': '061-830-5818', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '구례군'): {'department': '환경과', 'phone': '061-780-2141', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '담양군'): {'department': '환경과', 'phone': '061-380-3071', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '동구'): {'department': '자원순환과', 'phone': '062-608-2513', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '무안군'): {'department': '환경과 청소행정팀', 'phone': '061-450-5552', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '보성군'): {'department': '기후환경과 자원순환팀', 'phone': '061-850-5343', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '신안군'): {'department': '문화예술관광국 세계유산과', 'phone': '061-240-8446', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '여수시'): {'department': '자원순환과', 'phone': '061-659-3831', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '영광군'): {'department': '환경과', 'phone': '061-350-5341', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '영암군'): {'department': '환경기후과', 'phone': '061-470-2327', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '장성군'): {'department': '환경과 자원순환팀', 'phone': '061-390-7335', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '장흥군'): {'department': '환경관리과', 'phone': '061-860-6050', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '진도군'): {'department': '환경수질과 환경관리팀', 'phone': '061-540-3722', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '함평군'): {'department': '환경관리과 환경미화팀', 'phone': '061-320-1831', 'phone_kind': '기존 조사 연락처'},
 ('전남광주통합특별시', '해남군'): {'department': '환경과', 'phone': '061-530-5334', 'phone_kind': '기존 조사 연락처'},
 ('전북특별자치도', '고창군'): {'department': '환경위생과', 'phone': '063-560-2917', 'phone_kind': '기존 조사 연락처'},
 ('전북특별자치도', '무주군'): {'department': '환경과', 'phone': '063-320-2335', 'phone_kind': '기존 조사 연락처'},
 ('전북특별자치도', '완주군'): {'department': '자원순환과', 'phone': '063-290-2618', 'phone_kind': '기존 조사 연락처'},
 ('전북특별자치도', '익산시'): {'department': '청소자원과', 'phone': '063-859-5474', 'phone_kind': '기존 조사 연락처'},
 ('전북특별자치도', '임실군'): {'department': '환경보호과 자원순환 업무', 'phone': '063-640-2114', 'phone_kind': '대표'},
 ('전북특별자치도', '전주시'): {'department': '청소지원과 재활용 담당', 'phone': '063-281-8403', 'phone_kind': '기존 조사 연락처'},
 ('전북특별자치도', '진안군'): {'department': '안전환경국 환경과 자원순환팀', 'phone': '063-430-2114', 'phone_kind': '대표'},
 ('제주특별자치도', '서귀포시'): {'department': '생활환경과', 'phone': '064-120', 'phone_kind': '콜센터'},
 ('제주특별자치도', '제주시'): {'department': '생활환경과', 'phone': '064-120', 'phone_kind': '콜센터'},
 ('충청남도', '계룡시'): {'department': '환경위생과', 'phone': '042-840-2114', 'phone_kind': '대표'},
 ('충청남도', '부여군'): {'department': '환경과', 'phone': '041-830-2302~2304', 'phone_kind': '기존 조사 연락처'},
 ('충청남도', '천안시'): {'department': '청소행정과', 'phone': '1422-36', 'phone_kind': '콜센터'},
 ('충청북도', '괴산군'): {'department': '환경과 환경관리팀', 'phone': '043-830-3646', 'phone_kind': '기존 조사 연락처'},
 ('충청북도', '보은군'): {'department': '환경위생과', 'phone': '043-540-3000', 'phone_kind': '대표'},
 ('충청북도', '영동군'): {'department': '환경과', 'phone': '043-740-3873', 'phone_kind': '기존 조사 연락처'},
 ('충청북도', '옥천군'): {'department': '환경과', 'phone': '043-730-3454', 'phone_kind': '기존 조사 연락처'},
 ('충청북도', '음성군'): {'department': '청소위생과', 'phone': '043-871-3114', 'phone_kind': '대표'},
 ('충청북도', '제천시'): {'department': '자원순환과', 'phone': '043-641-5114', 'phone_kind': '대표'},
 ('충청북도', '진천군'): {'department': '식산업자원과', 'phone': '043-539-3462', 'phone_kind': '기존 조사 연락처'},
 ('충청북도', '청주시'): {'department': '자원정책과', 'phone': '043-201-4673', 'phone_kind': '기존 조사 연락처'},
 ('충청북도', '충주시'): {'department': '자원순환과', 'phone': '043-850-6921', 'phone_kind': '기존 조사 연락처'}}

def source_details(guard, sido, sigungu):
    r = guard.resolve(sido, sigungu)
    d = dict(r, license_type="미확인", license_basis="미확인",
             department=r.get("department") or "미확인",
             phone=r.get("phone") or "미확인",
             modified_date=r.get("modified_date") or "미확인")
    if r.get("link_origin") == "USER_REPORTED":
        t = r.get("reported_license")
        if t in {"0", "1", "2", "3", "4"}:
            d.update(license_type="제"+t+"유형", license_basis="사용자 확인 기록")
    elif r.get("url"):
        rows = guard.rights.get((sido, sigungu, r["url"]), [])
        if len(rows) == 1:
            row = rows[0]
            t = row.get("checked_license", "")
            status = row.get("rights_check_status", "")
            if t in {"KOGL0", "KOGL1", "KOGL2", "KOGL3", "KOGL4"} and status in {"NOTICE_CONFIRMED", "PRIOR_REPORTED_NOTICE", "PRIOR_CONFIRMED_RESTRICTION"}:
                d.update(license_type="제"+t[-1]+"유형", license_basis="기존 조사 기록 (현재 미재검증)")
    key = (sido, sigungu, r.get("url"))
    old = BACKUP_META.get(key, {})
    recovered = RECOVERED_META.get(key, {})
    for field in ("department", "phone"):
        if d[field] in {"미확인", "미표시", ""} and old.get(field):
            d[field] = old[field]
        if recovered.get(field) and (d[field] in {"미확인", "미표시", ""} or recovered.get("record_origin") == "2026-12-01 공식 페이지 직접 확인"):
            d[field] = recovered[field]
    if d["department"] == "미확인":
        d["department"] = DEPARTMENT_SUPPLEMENT.get(key, "미확인")
    d["contact_source_url"] = None
    contact = REGIONAL_CONTACT.get((sido, sigungu), {})
    # Do not combine an unrelated department and number into a false pair.
    missing = {"미확인", "미표시", ""}
    if r.get("url") and contact and all(d[f] in missing or d[f] == contact[f] for f in ("department", "phone")):
        if any(d[f] in missing for f in ("department", "phone")):
            for f in ("department", "phone"):
                if d[f] in missing:
                    d[f] = contact[f]
            d["contact_source_url"] = contact["source_url"]
    # Fill incomplete pairs with a matching department and telephone from one official source.
    new_contact = SEOUL_CONTACT_20261201.get((sido, sigungu))
    if r.get("url") and new_contact and any(d[f] in missing for f in ("department", "phone")):
        d.update(department=new_contact["department"], phone=new_contact["phone"], contact_source_url=new_contact["source_url"])
    d["phone_kind"] = "기존 수집 연락처"
    final_contact = FINAL_CONTACTS.get((sido, sigungu))
    if r.get("url") and final_contact and any(d.get(f) in missing for f in ("department", "phone")):
        d.update(final_contact)
        d["contact_source_url"] = None
        d["contact_origin"] = "이전 지역별 조사 기록 (현재 미재검증)"
    return d


def audit_sources(guard):
    rows = [(k, source_details(guard, *k)) for k in guard.links]
    assert all(not r["content_allowed"] for _, r in rows)
    missing = {"미확인", "미표시", ""}
    print("전체 지역:", len(rows))
    for field, label in [("url", "공식 링크"), ("department", "담당부서"), ("phone", "전화번호")]:
        gaps = [" ".join(k) for k, r in rows if not r.get(field) or r[field] in missing]
        print(f"{label} 확보: {len(rows)-len(gaps)} / {len(rows)}, 누락: {len(gaps)}")
        if gaps:
            print("누락 지역:", ", ".join(gaps))
    print("세 항목 모두 확보:", sum(bool(r.get("url")) and all(r[f] not in missing for f in ("department", "phone")) for _, r in rows))
    print("본문 허용:", sum(r["content_allowed"] for _, r in rows))
    print("DB 및 CSV 수정 없음")


if __name__ == "__main__" and "--audit" in __import__("sys").argv:
    root = Path(__file__).resolve().parent
    audit_sources(RegionalDisplay(root / "region_links.csv", root / "stage14_5_5_rights_review_v2.csv"))
    raise SystemExit(0)

import streamlit as st
import torch
from PIL import Image
from torchvision import transforms, models
from torch import nn

# =========================================================
# 1. 기본 설정
# =========================================================
MODEL_PATH = Path(__file__).resolve().parent / "recycling_model_all_v1.pth"
CLASS_PATH = Path(__file__).resolve().parent / "classes_all_v1.json"

st.set_page_config(
    page_title="AI 분리배출 안내",
    page_icon="♻️",
    layout="centered"
)

# =========================================================
# 2. 화면 디자인
# =========================================================
st.markdown("""
<style>
html, body, [class*="css"] {
    font-family: "Malgun Gothic", sans-serif;
}

.stApp {
    background: linear-gradient(180deg, #eaf7ef 0%, #f7fbf8 45%, #ffffff 100%);
    color: #234734;
}

.main .block-container,
[data-testid="stMainBlockContainer"] {
    max-width: 1400px;
    padding-top: 4.8rem !important;
    padding-bottom: 2.5rem !important;
}

header[data-testid="stHeader"] {
    background: rgba(0,0,0,0);
}

.brand-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1rem;
    color: #234734;
}

.brand-left {
    display: flex;
    align-items: center;
    gap: 12px;
}

.brand-icon {
    width: 54px;
    height: 54px;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 28px;
    background: linear-gradient(180deg, #dcf3e2, #c5e9d0);
    box-shadow: 0 8px 18px rgba(36, 92, 53, 0.10);
    border: 2px solid #356247;
}

.brand-name {
    font-size: 2.05rem;
    font-weight: 800;
    letter-spacing: -0.03em;
}

.brand-sub {
    color: #6c8876;
    font-size: 0.96rem;
    margin-top: 3px;
}

.brand-actions {
    display: flex;
    gap: 10px;
}

.icon-pill {
    width: 48px;
    height: 48px;
    border-radius: 999px;
    border: 1px solid #d7e9dc;
    background: rgba(255,255,255,0.95);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.15rem;
    box-shadow: 0 6px 14px rgba(36, 92, 53, 0.06);
}

.main-board {
    background: rgba(255,255,255,0.95);
    border: 3px solid #3d684b;
    border-radius: 34px;
    box-shadow: 0 18px 35px rgba(36, 92, 53, 0.08);
    overflow: hidden;
    margin-bottom: 1.4rem;
}

.board-toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    padding: 16px 18px;
    border-bottom: 1px solid #dcebe0;
    flex-wrap: wrap;
}

.toolbar-left, .toolbar-right {
    display: flex;
    gap: 10px;
    align-items: center;
    flex-wrap: wrap;
}

.pill, .pill-active, .tool-btn {
    border-radius: 14px;
    padding: 9px 16px;
    background: #f3faf5;
    border: 1px solid #d5e8d9;
    font-size: 0.98rem;
    color: #345b42;
    font-weight: 700;
}

.pill-active {
    background: #dbf2e3;
    border: 2px solid #5a8c68;
}

.tool-btn {
    background: #ffffff;
    font-weight: 600;
}

.board-inner {
    padding: 18px;
}

.hero-wrap {
    border: 2px dashed #d6e8db;
    border-radius: 28px;
    padding: 28px;
    background:
        linear-gradient(rgba(248, 253, 249, 0.96), rgba(248, 253, 249, 0.96)),
        radial-gradient(circle at 25px 22px, rgba(199, 233, 209, 0.24) 2px, transparent 3px);
}

.hero-left-card, .hero-right-card {
    height: 100%;
    border-radius: 26px;
    background: rgba(255,255,255,0.12);
}

.ai-label {
    display: inline-block;
    padding: 10px 18px;
    border-radius: 999px;
    background: #dff1e4;
    color: #355a42;
    font-weight: 700;
    font-size: 1rem;
    margin-bottom: 8px;
}

.version-badge {
    display: inline-block;
    padding: 6px 14px;
    border-radius: 999px;
    background: #edf5ef;
    color: #6b8773;
    font-weight: 700;
    font-size: 0.95rem;
    margin-bottom: 24px;
}

.hero-title {
    font-size: 4rem;
    line-height: 1.03;
    font-weight: 900;
    letter-spacing: -0.06em;
    color: #245c35;
    margin: 0;
}

.hero-highlight {
    display: inline-block;
    position: relative;
}

.hero-highlight::after {
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    bottom: 10px;
    height: 18px;
    background: rgba(186, 226, 196, 0.78);
    z-index: -1;
}

.hero-desc {
    margin-top: 24px;
    font-size: 1.08rem;
    line-height: 1.8;
    color: #5f7868;
}

.mascot {
    width: 108px;
    height: 108px;
    border-radius: 28px;
    background: linear-gradient(180deg, #daf1e1, #bfe3c7);
    border: 4px solid #3f6c4e;
    box-shadow: 0 10px 18px rgba(36,92,53,0.08);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 54px;
    margin-bottom: 18px;
}

.upload-title {
    font-size: 2.05rem;
    font-weight: 900;
    color: #245c35;
    letter-spacing: -0.03em;
    margin-top: 14px;
    margin-bottom: 10px;
    text-align: center;
}

.upload-subtitle {
    color: #6b8574;
    font-size: 1rem;
    margin-bottom: 14px;
    text-align: center;
}

.helper-line {
    text-align: center;
    color: #6a7f71;
    font-size: 0.98rem;
    margin: 12px 0 10px 0;
}

.examples-line {
    text-align: center;
    color: #4d6957;
    font-size: 1rem;
    font-weight: 700;
    margin: 16px 0 10px 0;
}

.examples-grid {
    display: flex;
    gap: 10px;
    justify-content: center;
    flex-wrap: wrap;
}

.example-thumb {
    width: 78px;
    height: 52px;
    border-radius: 14px;
    border: 2px solid #4b7a5a;
    background: linear-gradient(135deg, #e4f6e8, #cfead7);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.4rem;
}

.section-shell {
    background: rgba(255,255,255,0.96);
    border: 3px solid #3d684b;
    border-radius: 34px;
    box-shadow: 0 18px 35px rgba(36, 92, 53, 0.08);
    padding: 26px 26px 18px 26px;
    margin-bottom: 1.2rem;
}

.section-title {
    font-size: 1.8rem;
    font-weight: 900;
    color: #245c35;
    margin-bottom: 0.35rem;
    letter-spacing: -0.04em;
}

.section-sub {
    color: #637b69;
    line-height: 1.7;
    margin-bottom: 1rem;
}

.note-box {
    padding: 15px 16px;
    border-radius: 16px;
    background: #edf8ef;
    border: 1px solid #cce7d3;
    color: #376047;
    margin-bottom: 1rem;
}

.result-card {
    background: rgba(255,255,255,0.98);
    border: 2px solid #d8eadc;
    border-radius: 24px;
    padding: 20px;
    box-shadow: 0 10px 22px rgba(36, 92, 53, 0.05);
    margin-top: 10px;
    margin-bottom: 12px;
}

.result-title {
    font-size: 1.3rem;
    font-weight: 800;
    color: #245c35;
    margin-bottom: 0.45rem;
}

.info-ok {
    padding: 14px 16px;
    border-radius: 16px;
    background: #edf8ef;
    border: 1px solid #cce7d3;
    color: #2c5f3a;
    margin-bottom: 12px;
}

.info-warn {
    padding: 14px 16px;
    border-radius: 16px;
    background: #fff8e1;
    border: 1px solid #f0dfaa;
    color: #7a6521;
    margin-bottom: 12px;
}

.footer-box {
    text-align: center;
    color: #728778;
    line-height: 1.7;
    font-size: 0.96rem;
    padding: 8px 0 10px 0;
}

[data-testid="stFileUploader"],
[data-testid="stCameraInput"] {
    background: rgba(255,255,255,0.94);
    border: 2px dashed #d6e8db;
    border-radius: 22px;
    padding: 14px;
}

[data-baseweb="select"] > div,
[data-testid="stRadio"] label {
    border-radius: 14px !important;
}

.stButton > button {
    min-height: 50px;
    border-radius: 16px;
    font-weight: 800;
    font-size: 1rem;
    border: 2px solid #3f6a4d;
    background: linear-gradient(180deg, #dcf2e2, #bfe3c7);
    color: #245c35;
    box-shadow: 0 6px 0 rgba(53, 98, 71, 0.18);
}

.stButton > button:hover {
    border-color: #3f6a4d;
    color: #245c35;
}

[data-testid="stMarkdownContainer"] p {
    line-height: 1.7;
}

/* =====================================================
   반응형: 태블릿
   ===================================================== */
@media (max-width: 900px) {
    .main .block-container,
    [data-testid="stMainBlockContainer"] {
        width: 100% !important;
        max-width: 100% !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    .brand-bar {
        gap: 10px;
    }

    .brand-name {
        font-size: 1.75rem;
    }

    .hero-title {
        font-size: 3rem;
    }

    .section-shell,
    .main-board {
        width: 100%;
        box-sizing: border-box;
    }
}

/* =====================================================
   반응형: 휴대폰
   ===================================================== */
@media (max-width: 600px) {
    html, body {
        overflow-x: hidden !important;
    }

    .stApp {
        width: 100% !important;
        overflow-x: hidden !important;
    }

    .main .block-container,
    [data-testid="stMainBlockContainer"] {
        width: 100% !important;
        max-width: 100% !important;
        padding: 4rem 0.7rem 1.6rem !important;
        box-sizing: border-box !important;
    }

    /* 상단 로고 */
    .brand-bar {
        flex-direction: row;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        margin-bottom: 0.7rem;
    }

    .brand-left {
        min-width: 0;
        gap: 8px;
    }

    .brand-icon {
        width: 42px;
        height: 42px;
        min-width: 42px;
        border-radius: 13px;
        font-size: 22px;
    }

    .brand-name {
        font-size: 1.28rem;
        line-height: 1.15;
        white-space: nowrap;
    }

    .brand-sub {
        font-size: 0.72rem;
        line-height: 1.35;
        margin-top: 2px;
    }

    /* 우측 장식 아이콘은 모바일에서 공간을 많이 차지하므로 숨김 */
    .brand-actions {
        display: none;
    }

    /* 카드 */
    .main-board,
    .section-shell {
        width: 100%;
        max-width: 100%;
        border-width: 2px;
        border-radius: 22px;
        box-sizing: border-box;
    }

    .board-inner {
        padding: 10px;
    }

    .hero-wrap {
        padding: 16px 12px;
        border-radius: 20px;
    }

    .section-shell {
        padding: 18px 14px 14px 14px;
    }

    /* 텍스트 */
    .hero-title {
        font-size: 2.25rem;
        line-height: 1.08;
    }

    .hero-desc {
        margin-top: 17px;
        font-size: 0.92rem;
        line-height: 1.7;
    }

    .section-title {
        font-size: 1.45rem;
    }

    .section-sub,
    .upload-subtitle,
    .helper-line {
        font-size: 0.88rem;
    }

    .upload-title {
        font-size: 1.5rem;
    }

    .mascot {
        width: 78px;
        height: 78px;
        border-radius: 22px;
        border-width: 3px;
        font-size: 38px;
    }

    .ai-label {
        font-size: 0.88rem;
        padding: 8px 13px;
    }

    .version-badge {
        font-size: 0.78rem;
        padding: 5px 10px;
        margin-bottom: 16px;
    }

    /* 입력 컨트롤은 화면 폭에 맞춤 */
    [data-testid="stFileUploader"],
    [data-testid="stCameraInput"],
    [data-baseweb="select"],
    [data-testid="stSelectbox"],
    [data-testid="stRadio"] {
        width: 100% !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
    }

    [data-testid="stFileUploader"],
    [data-testid="stCameraInput"] {
        padding: 8px;
        border-radius: 17px;
    }

    /* 버튼 */
    .stButton > button {
        min-height: 44px;
        padding: 0.45rem 0.55rem;
        border-radius: 13px;
        font-size: 0.86rem;
        white-space: nowrap;
    }

    /* 상단 메뉴 3개는 모바일에서도 한 줄 유지 */
    [data-testid="stHorizontalBlock"]:has(button[key="nav_home"]) {
        flex-wrap: nowrap !important;
        gap: 0.35rem !important;
    }

    /* Streamlit 버전에 따라 :has가 적용되지 않아도 기본 columns가 동작하도록
       모든 컬럼 자체의 최소 너비를 제한 */
    [data-testid="column"] {
        min-width: 0 !important;
    }

    /* 이미지가 화면 밖으로 나가지 않게 */
    [data-testid="stImage"] img,
    img {
        max-width: 100% !important;
        height: auto !important;
    }

    .note-box,
    .result-card,
    .info-ok,
    .info-warn {
        font-size: 0.9rem;
        overflow-wrap: anywhere;
    }

    .footer-box {
        font-size: 0.78rem;
        padding-left: 4px;
        padding-right: 4px;
    }
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 3. 상단 브랜드
# =========================================================
st.markdown(
    """
    <div class="brand-bar">
        <div class="brand-left">
            <div class="brand-icon">♻️</div>
            <div>
                <div class="brand-name">AI 분리배출 안내</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# 4. 장치 설정
# =========================================================
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# =========================================================
# 5. AI 클래스 불러오기
# =========================================================
try:
    with open(CLASS_PATH, "r", encoding="utf-8") as f:
        class_names = json.load(f)
except FileNotFoundError:
    st.error(f"❌ '{CLASS_PATH}' 파일을 찾을 수 없습니다. app.py와 같은 폴더에 있는지 확인하세요.")
    st.stop()

num_classes = len(class_names)

CATEGORY_MAPPING = {
    '가구류': ['밥상', '서랍장', '소파', '수납장', '의자', '책상', '협탁', '액자'],
    '고철류': ['고철', '비철금속', '철옷걸이', '프라이팬'],
    '나무': ['도마'],
    '도기류': ['그릇류', '뚝배기', '컵', '화분', '받침', '장식품'],
    '비닐': ['과자봉지', '봉투', '에어캡', '포장재', '보호재'],
    '스티로폼': ['스티로폼'],
    '유리병': ['맥주병', '박카스병', '소주병', '음료수병'],
    '의류': ['레깅스', '상의', '외투', '원피스', '하의'],
    '전자제품': ['TV', '가습기', '냉장고', '믹서', '비디오플레이어', '선풍기', '오디오', '전기밥솥', '전기오븐', '전기히터', '전자레인지', '청소기', '컴퓨터', '프린터'],
    '종이류': ['상자류', '음료수곽', '종이봉투', '책자', '포장상자'],
    '캔류': ['맥주캔', '스팸류', '음료수캔', '커피캔', '통조림캔'],
    '페트': ['페트병'],
    '플라스틱류': ['대용량플라스틱통', '리필용기', '바구니', '욕실용품', '일회용음료수잔', '장남감', '주방용기', '포장용기'],
    '형광등': ['LED전구', '백열전구', '안정기내장형', '직관형', '콤팩트형', '환형']
}

# =========================================================
# 3개 자치구 세부 품목 조사 자료 (2026-12-01)
# 권한 확인된 종로구 대표 페이지의 사실만 재구성하여 표시.
# 중구/용산구 및 권한 미확인 보조 자료는 링크만 제공.
# 기존 RegionalDisplay의 본문 차단 및 DB/CSV 정책은 변경하지 않음.
# =========================================================
JONGNO_GUIDE = "https://www.jongno.go.kr/Main.do?menuId=1365&menuNo=1365"
JONGNO_BULKY = "https://www.jongno.go.kr/waste/mo/web/info/info.do"
APPLIANCE_GUIDE = "https://www.15990903.or.kr/portal/cnts/selectContents.do?cntnts_id=A1000005"
YONGSAN_GUIDE = "https://www.yongsan.go.kr/portal/main/contents.do?menuNo=200680"
YONGSAN_PDF = "https://clean.yongsan.go.kr/resources/images/user/recycleExhaust.pdf"
JUNGGU_GUIDE = "https://www.junggu.seoul.kr/content.do?cmsid=14189"
JUNGGU_GENERAL = "https://www.junggu.seoul.kr/content.do?cmsid=14187"
JUNGGU_EXCLUDED = "https://www.junggu.seoul.kr/content.do?cmsid=16602"
JUNGGU_BULKY = "https://www.junggu.seoul.kr/content.do?cmsid=14192"
JUNGGU_ELECTRIC = "https://www.junggu.seoul.kr/content.do?cmsid=16512"
JUNGGU_LAMPS = "https://www.junggu.seoul.kr/content.do?cmsid=14190"

# 상위 재질 기준은 개별 품목의 재질/상태가 일치할 때만 적용.
JONGNO_CATEGORY_RULES = {
    "가구류": "종량제봉투에 담기 어려운 가구는 대형폐기물로 별도 신고하세요. 규격별 수수료와 배출 장소는 신고 화면에서 확인하세요.",
    "고철류": "재활용 가능한 금속은 오염물과 다른 재질을 제거하여 금속류로 배출하세요.",
    "도기류": "도자기 재질은 유리병 수거함에 넣지 말고 불연성 종량제 PP마대에 담아 배출하세요.",
    "비닐": "내용물과 이물질을 제거하고 투명 또는 반투명 봉투에 비닐만 모아 배출하세요. 제거할 수 없는 오염이 있으면 종량제봉투를 이용하세요.",
    "스티로폼": "깨끗한 재활용 가능 스티로폼은 날리지 않게 묶어 배출하세요. 가전 완충재는 판매처 회수를 확인하고 코팅·오염된 제품은 재활용하지 마세요.",
    "유리병": "병을 비우고 헹군 뒤 뚜껑을 분리하세요. 보증금 대상 병은 반환하고 나머지는 유리병류로 배출하세요.",
    "의류": "재사용할 수 있는 헌옷은 가까운 의류수거함 또는 기증처를 이용하세요. 오염·훼손 의류는 별도 문의하세요.",
    "종이류": "테이프, 스프링 등 비종이 부속품을 제거하고 묶어 배출하세요. 코팅된 종이는 일반 종이류에서 제외하세요.",
    "캔류": "내용물을 비우고 헹군 뒤 금속캔류로 배출하세요.",
    "페트": "투명 음료·생수병은 비우고 라벨을 떼어 압착한 뒤 투명 또는 반투명 봉투에 따로 담으세요. 수거지역별 목요일 또는 금요일 배출이며 유색병은 일반 플라스틱류입니다.",
    "플라스틱류": "재활용 가능한 단일재질 용기는 비우고 다른 재질의 부착물을 제거하세요. 복합재질과 오염된 제품은 재활용 대상에서 제외하세요.",
    "형광등": "깨지지 않은 폐형광등은 단독주택의 경우 동주민센터, 공동주택은 단지 수거시설에 배출하세요.",
}
JONGNO_ITEM_OVERRIDES = {
    "액자": None,  # 크기 및 재질별 세부 기준 미확정
    "도마": None,  # 나무 도마 지역별 직접 근거 미확정
    "협탁": "대형 가구에 해당하면 별도 신고하세요. 협탁의 규격별 처리 기준은 신고 화면에서 확인하세요.",
    "화분": "도자기 화분은 유리병 재활용 대상이 아닙니다. 흙과 식물은 분리하고 도자기는 불연성 PP마대로 배출하세요.",
    "음료수곽": "종이팩이면 비우고 헹궈 말린 뒤 빨대 등 부속품을 떼어 일반 종이와 별도로 배출하세요. 수거 장소는 주민센터에 문의하세요.",
    "일회용음료수잔": "종로구 안내상 일회용 테이크아웃 플라스틱 음료컵은 일반 플라스틱 재활용 대상이 아닙니다. 종량제봉투로 배출하고 종이컵 등 다른 재질은 별도 확인하세요.",
    "장남감": "복합재질 완구는 플라스틱 수거함에 넣지 마세요. 일반 생활폐기물 여부를 확인하고 대형·전자완구는 별도 수거 기준을 확인하세요.",
    "욕실용품": "칫솔 등 복합재질 제품은 일반 플라스틱 재활용 대상에서 제외하세요. 단일재질 용기는 내용물과 부착물을 제거하세요.",
    "LED전구": None,  # 지역 내 수거 대상 확인 필요
    "백열전구": "폐형광등 수거함에 넣지 말고 불연성 폐기물로 배출하세요. 파손되지 않도록 주의하세요.",
    "프라이팬": "금속 재질이고 재활용 가능한 상태라면 음식물과 이물질을 제거하여 금속류로 배출하세요. 복합재질은 별도 확인하세요.",
    "철옷걸이": "단일 금속 재질일 때 금속류로 배출하세요. 혼합재질은 재활용 가능 여부를 확인하세요.",
    "대용량플라스틱통": "비우고 다른 재질의 부착물을 제거하세요. 재활용 가능한 용기만 배출하고 대형 제품은 신고 대상인지 확인하세요.",
    "리필용기": "내용물을 비우고 단일재질 용기와 비닐형 포장재를 구분하세요. 복합재질은 별도 확인하세요.",
}

# 보조 자료는 페이지 단위로 권한이 확인될 때까지 본문 대신 링크만 보관.
def research_links(district, category, item):
    if district == "종로구":
        if category == "전자제품":
            return [("폐가전 공식 수거 기준", APPLIANCE_GUIDE), ("종로구 대형폐기물 안내", JONGNO_BULKY)]
        if category == "가구류":
            return [("종로구 재활용 안내", JONGNO_GUIDE), ("종로구 대형폐기물 신청 안내", JONGNO_BULKY)]
        if item == "도마":
            return [("종로구 재활용 안내", JONGNO_GUIDE), ("분리의정석 도마 안내", "https://wasteguide.or.kr/front/dischargeMethod/dictionaryView.do?niIdx=99")]
        return [("종로구 재활용 안내", JONGNO_GUIDE)]
    if district == "중구":
        links = {
            "가구류": [("중구 대형폐기물", JUNGGU_BULKY)],
            "나무": [("중구 생활폐기물", JUNGGU_GENERAL)],
            "도기류": [("중구 생활폐기물", JUNGGU_GENERAL)],
            "전자제품": [("중구 폐가전", JUNGGU_ELECTRIC), ("폐가전 공식 수거 기준", APPLIANCE_GUIDE)],
            "형광등": [("중구 폐형광등", JUNGGU_LAMPS)],
            "플라스틱류": [("중구 재활용 안내", JUNGGU_GUIDE), ("중구 재활용 제외 품목", JUNGGU_EXCLUDED)],
        }
        return links.get(category, [("중구 재활용 안내", JUNGGU_GUIDE)])
    if district == "용산구":
        links = [("용산구 공식 안내", YONGSAN_GUIDE), ("용산구 게시 분리배출 가이드라인 PDF", YONGSAN_PDF)]
        if category == "전자제품":
            links.append(("폐가전 공식 수거 기준", APPLIANCE_GUIDE))
        return links
    return []


def build_researched_rules():
    result = {}
    for district in ("종로구", "중구", "용산구"):
        for category, items in CATEGORY_MAPPING.items():
            for item in items:
                method = None
                if district == "종로구":
                    method = JONGNO_ITEM_OVERRIDES.get(item, JONGNO_CATEGORY_RULES.get(category))
                result[("서울특별시", district, category, item)] = {
                    "method": method,
                    "license": "KOGL1" if method else "UNCONFIRMED",
                    "status": "조건부 상위기준 적용" if method else "공식 링크 안내 / 세부 검증 또는 이용권한 확인 필요",
                    "source_links": research_links(district, category, item),
                    "method_source_url": JONGNO_GUIDE if method else None,
                }
    return result


RESEARCHED_RULES = build_researched_rules()


def show_researched_disposal(sido, sigungu, category, item):
    if item == "장난감":
        item = "장남감"  # 모델 학습 클래스명 유지
    st.subheader("품목별 분리배출 방법")
    row = RESEARCHED_RULES.get((sido, sigungu, category, item))
    if row is None:
        st.info("해당 지역의 세부 품목 조사 자료는 아직 등록되지 않았습니다. 아래 공식 안내를 확인해 주세요.")
        return
    st.write("선택 품목: " + ("장난감" if item == "장남감" else item))
    if row["license"] == "KOGL1" and row["method"] and row["method_source_url"] == JONGNO_GUIDE and sigungu == "종로구" and sido == "서울특별시":
        st.write(row["method"])
    else:
        st.info("세부 배출 방법 또는 자료 이용권한이 확정되지 않아 공식 출처에서 확인해 주세요.")
    for label, url in row["source_links"]:
        st.link_button(label, url)


def get_category(item_name):
    if item_name == "기타":
        return None
    for category, items in CATEGORY_MAPPING.items():
        if item_name in items:
            return category
    return None

# =========================================================
# 6. AI 모델 불러오기
# =========================================================
@st.cache_resource
def load_model():
    model = models.resnet18(weights=None)
    model.fc = nn.Linear(model.fc.in_features, num_classes)
    model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
    model = model.to(device)
    model.eval()
    return model

try:
    model = load_model()
except Exception as e:
    st.error("❌ AI 모델을 불러오는 중 오류가 발생했습니다.")
    st.code(str(e))
    st.info("recycling_model_all_v1.pth 파일이 app.py와 같은 폴더에 있는지 확인하세요.")
    st.stop()

# =========================================================
# 7. 이미지 전처리
# =========================================================
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# =========================================================
# 8. AI 이미지 예측
# =========================================================
def predict_image(image):
    image = image.convert("RGB")
    image_tensor = transform(image)
    image_tensor = image_tensor.unsqueeze(0).to(device)
    with torch.no_grad():
        output = model(image_tensor)
        probabilities = torch.softmax(output, dim=1)
        confidence, predicted = torch.max(probabilities, 1)
    class_name = class_names[predicted.item()]
    confidence_value = confidence.item() * 100
    return class_name, confidence_value

# =========================================================
# 9. 지역 목록 / 기준 목록
# =========================================================
REGION_MAPPING = {'서울특별시': ['종로구', '중구', '용산구', '성동구', '광진구', '동대문구', '중랑구', '성북구', '강북구', '도봉구', '노원구', '은평구', '서대문구', '마포구', '양천구', '강서구', '구로구', '금천구', '영등포구', '동작구', '관악구', '서초구', '강남구', '송파구', '강동구'], '전남광주통합특별시': ['목포시', '여수시', '순천시', '나주시', '광양시', '동구', '서구', '남구', '북구', '광산구', '담양군', '곡성군', '구례군', '고흥군', '보성군', '화순군', '장흥군', '강진군', '해남군', '영암군', '무안군', '함평군', '영광군', '장성군', '완도군', '진도군', '신안군'], '부산광역시': ['중구', '서구', '동구', '영도구', '부산진구', '동래구', '남구', '북구', '해운대구', '사하구', '금정구', '강서구', '연제구', '수영구', '사상구', '기장군'], '대구광역시': ['중구', '동구', '서구', '남구', '북구', '수성구', '달서구', '달성군', '군위군'], '인천광역시': ['강화군', '옹진군', '제물포구', '영종구', '미추홀구', '연수구', '남동구', '부평구', '계양구', '서해구', '검단구'], '대전광역시': ['동구', '중구', '서구', '유성구', '대덕구'], '울산광역시': ['중구', '남구', '동구', '북구', '울주군'], '세종특별자치시': ['세종시'], '경기도': ['수원시', '성남시', '의정부시', '안양시', '부천시', '광명시', '평택시', '동두천시', '안산시', '고양시', '과천시', '구리시', '남양주시', '오산시', '시흥시', '군포시', '의왕시', '하남시', '용인시', '파주시', '이천시', '안성시', '김포시', '화성시', '광주시', '양주시', '포천시', '여주시', '연천군', '가평군', '양평군'], '강원특별자치도': ['춘천시', '원주시', '강릉시', '동해시', '태백시', '속초시', '삼척시', '홍천군', '횡성군', '영월군', '평창군', '정선군', '철원군', '화천군', '양구군', '인제군', '고성군', '양양군'], '충청북도': ['청주시', '충주시', '제천시', '보은군', '옥천군', '영동군', '증평군', '진천군', '괴산군', '음성군', '단양군'], '충청남도': ['천안시', '공주시', '당진시', '보령시', '아산시', '서산시', '논산시', '계룡시', '금산군', '부여군', '서천군', '청양군', '홍성군', '예산군', '태안군'], '전북특별자치도': ['전주시', '군산시', '익산시', '정읍시', '남원시', '김제시', '완주군', '진안군', '무주군', '장수군', '임실군', '순창군', '고창군', '부안군'], '경상북도': ['포항시', '경주시', '김천시', '안동시', '구미시', '영주시', '영천시', '상주시', '문경시', '경산시', '의성군', '청송군', '영양군', '영덕군', '청도군', '고령군', '성주군', '칠곡군', '예천군', '봉화군', '울진군', '울릉군'], '경상남도': ['창원시', '진주시', '통영시', '사천시', '김해시', '밀양시', '거제시', '양산시', '의령군', '함안군', '창녕군', '고성군', '남해군', '하동군', '산청군', '함양군', '거창군', '합천군'], '제주특별자치도': ['제주시', '서귀포시']}
materials = ["가구류", "고철류", "나무", "도기류", "비닐", "스티로폼", "유리병", "의류", "전자제품", "종이류", "캔류", "페트", "플라스틱류", "형광등"]

# =========================================================
# 10. DB 검색
# =========================================================
# Stage 43: fail closed; no unapproved disposal text is queried or shown.
BASE_DIR = Path(__file__).resolve().parent

MIN_WASTE_CONFIDENCE = 70.0

def accept_waste_prediction(item, confidence, selected_material):
    category = get_category(item)
    return category is not None and category == selected_material and MIN_WASTE_CONFIDENCE <= confidence <= 100.0


def show_official_source(sido, sigungu):
    st.subheader("지역별 공식 분리배출 안내")
    try:
        guard = RegionalDisplay(BASE_DIR / "region_links.csv",
                                BASE_DIR / "stage14_5_5_rights_review_v2.csv")
        r = source_details(guard, sido, sigungu)
        st.markdown("**" + r["source"] + "**")
        if r.get("url"):
            st.link_button("공식 분리배출 안내 열기", r["url"])
        st.text("담당부서: " + r["department"])
        st.text(("대표전화: " if r.get("phone_kind") == "대표" else "민원콜센터: " if r.get("phone_kind") == "콜센터" else "전화번호: ") + r["phone"])
        if r.get("contact_origin"):
            st.caption(r["contact_origin"])
        if r.get("contact_source_url") and r["contact_source_url"] != r.get("url"):
            st.caption("연락처는 해당 지역의 기존 별도 조사 자료 기준입니다.")
            st.caption("연락처 참고 출처: " + r["contact_source_url"])
        st.caption("본 서비스는 비상업적 목적으로 제작되었습니다.")
        st.caption("출처: " + r["source"])
        return r
    except (OSError, ValueError, KeyError, TypeError):
        st.warning("공식 출처 자료를 불러오지 못했습니다. 지역별 본문은 제공하지 않습니다.")
        return None

# =========================================================
# 11. 메인 상단 보드
# =========================================================
# =========================================================
# 11. 화면 전환 상태
# =========================================================
# Anonymous cloud archive: browser retains credentials; server verifies the user JWT.
ARCHIVE_BUCKET = "recycling-images"


def archive_config():
    from urllib.parse import urlsplit
    url = str(st.secrets["SUPABASE_URL"]).rstrip("/")
    key = str(st.secrets["SUPABASE_KEY"])
    host = urlsplit(url)
    if host.scheme != "https" or not host.hostname or not host.hostname.endswith(".supabase.co") or host.netloc != host.hostname or host.path or host.query or host.fragment:
        raise ValueError("Invalid Supabase URL")
    # Never send a service-role or secret key to the browser.
    if key.startswith("sb_publishable_"):
        pass
    else:
        import base64
        try:
            part = key.split(".")[1]
            claims = json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
            if claims.get("role") != "anon":
                raise ValueError("Not an anon key")
        except Exception:
            raise ValueError("Use the publishable or legacy anon key only") from None
    return url, key


def archive_request(method, route, token, *, params=None, data=None, json_body=None, headers=None):
    import requests
    url, key = archive_config()
    h = {"apikey": key, "Authorization": "Bearer " + token}
    h.update(headers or {})
    response = requests.request(method, url + route, headers=h, params=params, data=data,
                                json=json_body, timeout=(5, 25), allow_redirects=False)
    if not 200 <= response.status_code < 300:
        raise RuntimeError(f"Archive API HTTP {response.status_code}")
    return response


def archive_browser(allow_create=False):
    from streamlit.components.v1 import declare_component
    try:
        url, key = archive_config()
        folder = Path(__file__).resolve().parent / "archive_browser"
        component = declare_component("recycling_archive_browser", path=str(folder))
        state = component(url=url, public_key=key, allow_create=bool(allow_create),
                          key="anonymous_archive_browser", default=None)
    except Exception:
        st.warning("보관함 연결 설정을 확인해 주세요. 사진 분석은 계속 이용할 수 있습니다.")
        return "error", None
    if not isinstance(state, dict):
        return "pending", None
    status = state.get("status")
    token = state.get("access_token")
    if status == "ready" and isinstance(token, str) and len(token) < 16000:
        try:
            user = archive_request("GET", "/auth/v1/user", token).json()
            uid = str(uuid.UUID(user["id"]))
            if user.get("is_anonymous") is not True:
                raise ValueError("Not an anonymous account")
            return "ready", (uid, token)
        except Exception:
            st.warning("보관함 인증 정보를 확인하지 못했습니다. 잠시 후 다시 열어 주세요.")
            return "error", None
    if status == "error":
        st.warning("보관함 연결에 실패했습니다. 브라우저 저장소 허용 여부와 Supabase 설정을 확인해 주세요. 기록은 임의로 초기화하지 않습니다.")
        return "error", None
    return ("pending" if allow_create else "empty"), None


def archive_rows(uid, token, **filters):
    params = {"user_id": "eq." + uid, **filters}
    return archive_request("GET", "/rest/v1/recycling_history", token, params=params).json()


def archive_image_path(uid, path):
    from urllib.parse import quote
    if not isinstance(path, str) or not path.startswith(uid + "/"):
        raise ValueError("Invalid image path")
    name = path.split("/", 1)[1]
    if not name.endswith(".jpg") or str(uuid.UUID(name[:-4])) + ".jpg" != name:
        raise ValueError("Invalid image name")
    return quote(path, safe="/")


def archive_remove_image(uid, token, path):
    archive_image_path(uid, path)
    archive_request("DELETE", "/storage/v1/object/" + ARCHIVE_BUCKET, token,
                    json_body={"prefixes": [path]})


def archive_save(identity, image, sido, sigungu, category, item, confidence):
    uid, token = identity
    preview = image.convert("RGB")
    preview.thumbnail((640, 640))
    buf = io.BytesIO()
    preview.save(buf, format="JPEG", quality=85)
    payload = buf.getvalue()
    fingerprint = hashlib.sha256(payload + json.dumps([sido,sigungu,category,item], ensure_ascii=False).encode()).hexdigest()
    record_id = str(uuid.uuid5(uuid.UUID(uid), fingerprint))
    if archive_rows(uid, token, select="id", id="eq." + record_id):
        return False
    path = f"{uid}/{uuid.uuid4()}.jpg"
    archive_request("POST", "/storage/v1/object/" + ARCHIVE_BUCKET + "/" + archive_image_path(uid,path), token,
                    data=payload, headers={"Content-Type":"image/jpeg", "x-upsert":"false"})
    record = dict(id=record_id,user_id=uid,sido=sido,sigungu=sigungu,category=category,item=item,confidence=float(confidence),image_path=path)
    try:
        archive_request("POST", "/rest/v1/recycling_history", token, json_body=record,
                        headers={"Prefer":"return=minimal"})
    except Exception:
        # Verify whether insert committed before attempting to remove the uploaded image.
        try:
            existing = archive_rows(uid,token,select="image_path",id="eq."+record_id)
            if existing and existing[0]["image_path"] == path:
                return True
            archive_remove_image(uid,token,path)
            if existing:
                return False
        except Exception:
            pass
        raise
    return True


def archive_list(identity):
    uid,token=identity
    rows=[]
    while True:
        batch=archive_rows(uid,token,select="id,created_at,sido,sigungu,category,item,confidence,image_path",
                           order="created_at.desc,id.desc",offset=len(rows),limit=200)
        rows.extend(batch)
        if len(batch)<200:
            return rows


def archive_download(identity,path):
    uid,token=identity
    return archive_request("GET", "/storage/v1/object/authenticated/"+ARCHIVE_BUCKET+"/"+archive_image_path(uid,path), token).content


def archive_delete(identity, record_id):
    uid,token=identity
    rows=archive_rows(uid,token,select="image_path",id="eq."+record_id)
    if not rows:
        return
    path=rows[0].get("image_path")
    if path:
        archive_remove_image(uid,token,path)
    archive_request("DELETE", "/rest/v1/recycling_history", token,
                    params={"id":"eq."+record_id,"user_id":"eq."+uid})


def show_archive():
    st.subheader("보관함")
    st.caption("같은 브라우저에서 이전 기록을 확인할 수 있습니다. 동의한 사진과 분석 결과만 클라우드에 저장합니다. 브라우저 데이터를 삭제하면 기존 기록에 다시 접근할 수 없습니다.")
    status, identity = archive_browser(False)
    if status == "pending":
        st.info("보관함을 불러오는 중입니다.")
        return
    if status == "empty":
        st.info("저장된 기록이 없습니다. 사진 업로드에서 기록 저장을 선택한 후 AI 분석을 진행하세요.")
        return
    if identity is None:
        return
    uid, _ = identity
    try:
        rows = archive_list(identity)
    except Exception:
        st.error("보관함을 불러올 수 없습니다. 잠시 후 다시 시도하세요.")
        return
    if not rows:
        st.info("저장된 기록이 없습니다. 저장에 동의한 후 AI 분석을 진행하세요.")
        return
    st.caption(f"저장된 기록: {len(rows)}개")
    ids = {row["id"]: row for row in rows}
    selected = st.selectbox("기록 선택", list(ids), format_func=lambda i: f'{ids[i]["created_at"][:10]} | {ids[i]["sigungu"]} | {ids[i]["item"]}')
    row = ids[selected]
    try:
        if row.get("image_path") and row["image_path"].startswith(f"{uid}/"):
            payload = archive_download(identity, row["image_path"])
            st.image(payload, caption="저장된 폐기물 사진", width=300)
    except Exception:
        st.warning("저장된 사진을 불러오지 못했습니다.")
    st.write(f'지역: {row["sido"]} {row["sigungu"]}')
    st.write(f'품목: {row["category"]} / {row["item"]}')
    if row.get("confidence") is not None:
        st.write(f'분석 당시 AI 신뢰도: {row["confidence"]:.2f}%')
    if get_category(row["item"]) is not None:
        show_researched_disposal(row["sido"],row["sigungu"],row["category"],row["item"])
    show_official_source(row["sido"],row["sigungu"])
    if st.button("선택 기록 삭제", key="archive_delete"):
        try:
            archive_delete(identity,selected)
            st.rerun()
        except Exception:
            st.error("기록 삭제에 실패했습니다. 다시 시도하세요.")


if "current_page" not in st.session_state:
    st.session_state.current_page = "AI 분리배출"

# Permanent selection state must not share keys with conditional widgets.
# Streamlit removes widget state when that widget is absent in a rerun.
def ensure_selection_state():
    state = st.session_state
    if state.get("selected_sido") not in REGION_MAPPING:
        state.selected_sido = next(iter(REGION_MAPPING))
    options = REGION_MAPPING[state.selected_sido]
    if state.get("selected_sigungu") not in options:
        state.selected_sigungu = options[0]
    if state.get("selected_material") not in materials:
        state.selected_material = materials[0]


def save_sido_selection():
    state = st.session_state
    state.selected_sido = state["_region_sido_widget"]
    # A city from the old province must not survive a province change.
    state.selected_sigungu = REGION_MAPPING[state.selected_sido][0]
    state["_region_sigungu_widget"] = state.selected_sigungu


def save_sigungu_selection():
    state = st.session_state
    candidate = state["_region_sigungu_widget"]
    if candidate in REGION_MAPPING[state.selected_sido]:
        state.selected_sigungu = candidate


def save_material_selection():
    state = st.session_state
    candidate = state["_material_widget"]
    if candidate in materials:
        state.selected_material = candidate


ensure_selection_state()


def change_page(page_name):
    st.session_state.current_page = page_name
    st.rerun()


# =========================================================
# 12. 상단 기능 버튼
# =========================================================
nav1, nav2, nav3, nav4 = st.columns(4)

with nav1:
    if st.button(
        "AI 분리배출",
        key="nav_home",
        type="primary" if st.session_state.current_page == "AI 분리배출" else "secondary",
        use_container_width=True,
    ):
        change_page("AI 분리배출")

with nav2:
    if st.button(
        "기준 선택",
        key="nav_standard",
        type="primary" if st.session_state.current_page == "기준 선택" else "secondary",
        use_container_width=True,
    ):
        change_page("기준 선택")

with nav3:
    if st.button(
        "사진 업로드",
        key="nav_upload",
        type="primary" if st.session_state.current_page == "사진 업로드" else "secondary",
        use_container_width=True,
    ):
        change_page("사진 업로드")

with nav4:
    if st.button("보관함", key="nav_archive", type="primary" if st.session_state.current_page == "보관함" else "secondary", use_container_width=True):
        change_page("보관함")

st.markdown('<div style="height:0.7rem;"></div>', unsafe_allow_html=True)


# =========================================================
# 13. AI 분리배출 - 기본 화면
# =========================================================
if st.session_state.current_page == "AI 분리배출":
    st.markdown('<div class="main-board">', unsafe_allow_html=True)
    st.markdown('<div class="board-inner">', unsafe_allow_html=True)
    st.markdown('<div class="hero-wrap">', unsafe_allow_html=True)

    left_col, right_col = st.columns([1.05, 1], gap="large")

    with left_col:
        st.markdown('<div class="hero-left-card">', unsafe_allow_html=True)
        st.markdown('<div class="mascot">♻️</div>', unsafe_allow_html=True)
        st.markdown('<div class="ai-label">AI 분리배출 가이드</div>', unsafe_allow_html=True)
        st.markdown('<div class="version-badge">v1.0 Recycling</div>', unsafe_allow_html=True)
        st.markdown(
            '<h1 class="hero-title"><span class="hero-highlight">분리배출,</span><br>1초만에 끝</h1>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="hero-desc">'
            '쓰레기 사진을 올리거나 촬영하면<br>'
            'AI가 품목을 인식하고 등록된 분리배출 정보를 찾아드려요.<br>'
            '상단의 <b>기준 선택</b>에서 지역과 분류를 고르고,<br>'
            '<b>사진 업로드</b>에서 촬영 또는 이미지 업로드를 진행할 수 있어요.'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with right_col:
        st.markdown(
            '<div class="hero-right-card" style="padding:2rem 1rem;">'
            '<div class="section-title">♻️ 이용 순서</div>'
            '<div class="result-card">'
            '<b>1. 기준 선택</b><br>거주 지역과 분리배출 상위 분류를 선택합니다.<br><br>'
            '<b>2. 사진 업로드</b><br>카메라로 촬영하거나 저장된 사진을 선택합니다.<br><br>'
            '<b>3. AI 분석</b><br>인식 결과와 등록된 분리배출 정보를 확인합니다.'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )

    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


# =========================================================
# 14. 기준 선택 화면
# =========================================================
elif st.session_state.current_page == "기준 선택":
    st.markdown('<div class="main-board">', unsafe_allow_html=True)
    st.markdown('<div class="board-inner">', unsafe_allow_html=True)
    st.markdown('<div class="hero-wrap">', unsafe_allow_html=True)

    st.markdown('<div class="section-title">📍 지역 선택</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">거주 지역을 선택해주세요. 현재 지역 선택값은 이후 사진 업로드 화면에서도 유지됩니다.</div>',
        unsafe_allow_html=True,
    )

    region_col1, region_col2 = st.columns(2)

    # Restore temporary widget keys before rendering. Callbacks commit edits
    # to the permanent keys before the next rerun begins.
    st.session_state["_region_sido_widget"] = st.session_state.selected_sido
    with region_col1:
        selected_sido = st.selectbox(
            "시·도",
            list(REGION_MAPPING.keys()),
            key="_region_sido_widget",
            on_change=save_sido_selection,
        )

    sigungu_options = REGION_MAPPING[selected_sido]
    st.session_state["_region_sigungu_widget"] = st.session_state.selected_sigungu
    with region_col2:
        selected_sigungu = st.selectbox(
            "시·군·구",
            sigungu_options,
            key="_region_sigungu_widget",
            on_change=save_sigungu_selection,
        )

    st.markdown('<div class="section-title" style="margin-top:1.5rem;">♻️ 분리배출 기준</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">AI가 인식한 세부 품목의 상위 분류를 선택해주세요. 예: 가구류, 전자제품, 종이류 등</div>',
        unsafe_allow_html=True,
    )

    st.session_state["_material_widget"] = st.session_state.selected_material
    selected_material = st.selectbox(
        "분류 항목",
        materials,
        key="_material_widget",
        on_change=save_material_selection,
        label_visibility="collapsed"
    )

    selected_region = f"{selected_sido} {selected_sigungu}"
    st.markdown(
        f'<div class="note-box">선택한 지역: <b>{selected_region}</b> &nbsp;&nbsp;|&nbsp;&nbsp; 선택한 분류: <b>{selected_material}</b></div>',
        unsafe_allow_html=True,
    )

    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)



# =========================================================
# 15. 사진 업로드 화면
# =========================================================
elif st.session_state.current_page == "사진 업로드":
    selected_sido = st.session_state.selected_sido
    selected_sigungu = st.session_state.selected_sigungu
    selected_material = st.session_state.selected_material
    selected_region = f"{selected_sido} {selected_sigungu}"

    st.markdown('<div class="main-board">', unsafe_allow_html=True)
    st.markdown('<div class="board-inner">', unsafe_allow_html=True)
    st.markdown('<div class="hero-wrap">', unsafe_allow_html=True)

    st.markdown('<div class="section-title" style="text-align:center;">📷 쓰레기 사진 고르기</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub" style="text-align:center;">카메라로 직접 촬영하거나 JPG · PNG · WebP 이미지를 업로드할 수 있어요.</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div class="note-box" style="text-align:center;">현재 기준: <b>{selected_region}</b> &nbsp; / &nbsp; <b>{selected_material}</b></div>',
        unsafe_allow_html=True,
    )

    input_method = st.radio(
        "사진 입력 방법",
        ["📸 카메라 촬영", "🖼️ 사진 업로드"],
        horizontal=True,
        label_visibility="collapsed",
        key="input_method"
    )

    if input_method == "📸 카메라 촬영":
        uploaded_file = st.camera_input(
            "폐기물을 화면에 맞춘 뒤 촬영하세요.",
            key="camera_input"
        )
    else:
        uploaded_file = st.file_uploader(
            "이미지를 선택하세요.",
            type=["jpg", "jpeg", "png", "webp"],
            key="image_uploader"
        )

    st.markdown('<div class="helper-line">사진을 선택하면 아래에서 AI 분석을 진행할 수 있어요.</div>', unsafe_allow_html=True)
    st.markdown('<div class="examples-line">예시 품목</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="examples-grid">'
        '<div class="example-thumb">🥤</div>'
        '<div class="example-thumb">🗞️</div>'
        '<div class="example-thumb">🥫</div>'
        '<div class="example-thumb">💡</div>'
        '<div class="example-thumb">🪑</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # -----------------------------------------------------
    # 이미지 표시 및 AI 분석
    # -----------------------------------------------------
    if uploaded_file is not None:
        try:
            image = Image.open(io.BytesIO(uploaded_file.getvalue()))
            image.load()
        except Exception as e:
            st.error("❌ 이미지를 불러오는 중 오류가 발생했습니다.")
            st.code(str(e))
            st.stop()

        st.markdown('<div class="section-shell">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">🖼️ 선택한 사진</div>', unsafe_allow_html=True)
        st.image(image, caption="선택한 폐기물 이미지", use_container_width=True)

        save_history = st.checkbox("이 분석 기록을 보관함에 저장 (축소 사진 및 결과 저장)", value=False, key="archive_save_opt_in")
        identity = None
        if save_history:
            st.caption("사진 및 분석 결과가 Supabase에 저장됩니다. 같은 브라우저에서 조회·삭제할 수 있습니다. 개인 정보가 포함된 사진은 저장하지 마세요.")
            archive_status, identity = archive_browser(True)
            if archive_status == "pending":
                st.info("보관함을 준비하고 있습니다. 준비가 끝나면 분석 버튼을 사용할 수 있습니다.")
            elif identity is not None:
                st.caption("보관함 저장 준비 완료")
        if st.button("🔍 AI 분석하기", use_container_width=True, key="analyze_button", disabled=bool(save_history and identity is None)):
            with st.spinner("🤖 AI가 이미지를 분석하고 있습니다..."):
                try:
                    result, confidence = predict_image(image)
                except Exception as e:
                    st.error("❌ AI 이미지 분석 중 오류가 발생했습니다.")
                    st.code(str(e))
                    st.stop()

            # Closed-set classifier cannot guarantee detection of unrelated objects.
            # Conservative rejection heuristic; tune on held-out waste/non-waste images.
            if not accept_waste_prediction(result, confidence, selected_material):
                st.warning("폐기물이 아니거나 선택한 분류에 해당하는 폐기물인지 판단하기 어렵습니다. 폐기물이 잘 보이도록 다시 촬영하거나 사진을 다시 업로드해 주세요. 필요하면 기준 선택에서 분류를 변경해 주세요.")
                st.stop()

            display_result = get_category(result) or result
            if save_history and identity is not None:
                try:
                    saved = archive_save(identity, image, selected_sido, selected_sigungu, get_category(result) or "기타", result, confidence)
                    st.success("보관함에 저장했습니다." if saved else "동일한 기록이 이미 보관함에 있습니다.")
                except Exception:
                    st.warning("분석은 완료했지만 보관함 저장에 실패했습니다. Supabase 연결 설정을 확인하세요.")


            st.markdown('<div class="section-title" style="margin-top:1.2rem;">🤖 AI 인식 결과</div>', unsafe_allow_html=True)
            st.markdown('<div class="result-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="result-title">AI가 인식한 품목: {display_result}</div>', unsafe_allow_html=True)
            st.write(f"세부 인식 품목: **{result}**")
            st.write(f"AI 신뢰도: **{confidence:.2f}%**")
            st.progress(min(int(confidence), 100))
            st.caption("※ AI 신뢰도는 모델이 해당 결과를 얼마나 높은 확률로 예측했는지를 나타내며, 실제 정답률을 의미하지 않습니다.")
            st.markdown('</div>', unsafe_allow_html=True)
            if get_category(result) is not None:
                show_researched_disposal(selected_sido, selected_sigungu, get_category(result), result)
            show_official_source(selected_sido, selected_sigungu)


        st.markdown('</div>', unsafe_allow_html=True)



elif st.session_state.current_page == "보관함":
    show_archive()


# =========================================================
# 16. 하단 안내
# =========================================================
st.markdown(
    '<div class="footer-box">'
    '♻️ <b>AI 이미지 분류 모델 + 지역별 공식 출처 안내</b><br>'
    '상단 버튼으로 설명, 기준 선택, 사진 업로드, 보관함 화면을 전환할 수 있습니다.<br>'
    '분리배출 방법은 지역 및 배출시설에 따라 달라질 수 있으니 실제 배출 전 공식 안내를 확인하세요.'
    '</div>',
    unsafe_allow_html=True,
)
