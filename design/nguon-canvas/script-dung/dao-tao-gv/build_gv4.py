# -*- coding: utf-8 -*-
# Đợt 4 cổng Giáo viên: GV-10, 11, 12, 13, 14, 15. (GV-16 dừng: thiếu khuôn báo cáo theo tháng. GV-17, 18 để đợt 5.)
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build_gv3 as G3
import build_gv2 as G
import build_khuon as K
from build_khuon import ic,I,page,phone
from build_gv2 import tag,empty,sk,pcshell,with_dlg,EXTRA_PC,IC_I,IC_L,IC_C
from build_gv3 import roi,backfix,DIRTY,savefoot,X,PLUS

K.CSS=K.CSS+('.sel{width:100%;box-sizing:border-box;min-height:44px;padding:0 10px;font:inherit;font-size:14px;border:1px solid var(--border-default,#D9D2C7);border-radius:8px;background:var(--bg-surface);color:inherit}'
 '.fld{display:flex;flex-direction:column;gap:6px}.fld>label{font-size:13px;font-weight:600}.errt{color:var(--danger-600,#C62828);font-size:12px}'
 '.sg{display:flex;gap:6px}.sg button{flex:1;min-height:44px;border:1px solid var(--border-default,#D9D2C7);border-radius:8px;background:var(--bg-surface);font:inherit;font-size:14px;cursor:pointer;color:inherit}.sg button[aria-pressed=true]{background:var(--brand-500);border-color:var(--brand-500);color:#fff;font-weight:600}'
 '.wrapt td{white-space:normal;line-height:1.4}.trow{display:flex;align-items:center;gap:10px;width:100%;text-align:left;font:inherit;color:inherit;cursor:pointer;padding:10px 14px;border:0;background:transparent;border-top:1px solid var(--divider)}')
NEXT=ic(I['next'])

# ---------------------------------------------------------------- JS đợt 4
EXTRA4=r"""
    let dirty = false; const setDirty = v => { dirty = v; const d = root.querySelector('[data-dirty]'); if (d) d.style.display = v ? '' : 'none'; };
    const GROUPS = {
      dn: { 'Chuyển lớp': ['Đổi giờ học', 'Đổi trình độ', 'Đổi giáo viên', 'Khác môn'], 'Đổi lịch học': ['Dời một buổi', 'Đổi ca cố định', 'Xin học bù'], 'Bảo lưu': ['Bảo lưu mới', 'Gia hạn bảo lưu', 'Quay lại học sớm'], 'Dừng học': ['Dừng học'] },
      kn: { 'Chương trình học': ['Nội dung khó hoặc dễ', 'Tiến độ', 'Không bám chương trình trên trường', 'Tài liệu'], 'Phương pháp giảng dạy': ['Cách giảng khó hiểu', 'BTVN nhiều hoặc ít', 'Kiểm tra đánh giá', 'Quản lý lớp'], 'Vận hành': ['Đổi lịch đột xuất', 'Phòng học, cơ sở vật chất', 'Sĩ số', 'Thông báo chậm'], 'Khác': ['Khác'] } };
    const fill = (sel, arr) => { sel.innerHTML = arr.map(x => '<option>' + x + '</option>').join(''); };
    const setType = k => { const g = root.querySelector('[data-grp]'); const s = root.querySelector('[data-sub]'); if (!g) return; fill(g, Object.keys(GROUPS[k])); fill(s, GROUPS[k][g.value]); };
    root.addEventListener('change', ev => { if (ev.target.matches('[data-grp]')) { const k = root.querySelector('[data-type] [aria-pressed=true]').getAttribute('data-v'); fill(root.querySelector('[data-sub]'), GROUPS[k][ev.target.value]); } if (ev.target.matches('select,input,textarea')) setDirty(true); });
    root.addEventListener('input', ev => { if (ev.target.matches('input,textarea')) setDirty(true); const sc = ev.target.closest('[data-score10]'); if (sc) { sc.value = sc.value.replace(/[^0-9.,]/g, '').slice(0, 4); const v = parseFloat(sc.value.replace(',', '.')); const er = root.querySelector('[data-scerr]'); if (er) er.style.display = (sc.value && (isNaN(v) || v < 0 || v > 10)) ? '' : 'none'; } });
    root.addEventListener('click', ev => { const nd = ev.target.closest('[data-needdesc]'); if (!nd) return; const t = root.querySelector('[data-desc]'); const er = root.querySelector('[data-descerr]'); if (!t.value.trim()) { ev.stopPropagation(); ev.preventDefault(); er.style.display = ''; t.classList.add('hmt-input-err'); t.focus(); } else { er.style.display = 'none'; t.classList.remove('hmt-input-err'); } }, true);
    root.addEventListener('click', ev => { const sb = ev.target.closest('[data-submit]'); if (!sb) return; ev.stopPropagation();
      let ok = true; const sc = root.querySelector('[data-score10]'); const v = parseFloat((sc.value || '').replace(',', '.')); const e1 = root.querySelector('[data-scerr]');
      if (isNaN(v) || v < 0 || v > 10) { e1.style.display = ''; sc.classList.add('hmt-input-err'); ok = false; } else { e1.style.display = 'none'; sc.classList.remove('hmt-input-err'); }
      [['td', '[data-err-td]'], ['pl', '[data-err-pl]']].forEach(a => { const has = root.querySelector('[data-grp15="' + a[0] + '"] [aria-pressed=true]'); root.querySelector(a[1]).style.display = has ? 'none' : ''; if (!has) ok = false; });
      if (!ok) { const f = Array.from(root.querySelectorAll('.errt')).find(x => x.style.display !== 'none'); if (f && f.scrollIntoView) f.scrollIntoView({ block: 'center' }); toast('Chưa đủ: bổ sung các trường báo đỏ.'); return; }
      setDirty(false); root.querySelectorAll('input,textarea,select').forEach(x => { x.disabled = true; }); root.querySelectorAll('[data-pick] button').forEach(b => { b.disabled = true; });
      root.querySelectorAll('[data-foot]').forEach(f => { f.style.display = 'none'; }); const st = root.querySelector('[data-status]'); if (st) { st.className = 'hmt-tag hmt-tag-success'; st.textContent = 'Hoàn thành'; } const bn = root.querySelector('[data-banner]'); if (bn) bn.style.display = '';
      toast('Đã nộp kết quả cho sale.'); }, true);
    root.addEventListener('click', ev => {
      const p = ev.target.closest('[data-pick] button'); if (p) { p.parentElement.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', 'false')); p.setAttribute('aria-pressed', 'true'); setDirty(true); if (p.parentElement.hasAttribute('data-type')) setType(p.getAttribute('data-v')); return; }
      if (ev.target.closest('[data-back]')) { if (dirty) root.querySelector('[data-dlg="roi"]').style.display = 'flex'; else toast('Quay lại màn trước.'); return; }
      if (ev.target.closest('[data-leave-ok]')) { root.querySelector('[data-dlg="roi"]').style.display = 'none'; setDirty(false); toast('Đã rời màn, bỏ thay đổi chưa lưu.'); return; }
      if (ev.target.closest('[data-save]')) setTimeout(() => setDirty(false), 950);
    });
    root.addEventListener('click', ev => { const nv = ev.target.closest('[data-nav]'); if (!nv) return; if (dirty) { ev.stopPropagation(); root.querySelector('[data-dlg="roi"]').style.display = 'flex'; } }, true);
"""
def PP(root,title,w,h,inner): return page(root,title,w,h,inner,EXTRA_PC+EXTRA4)

# ---------------------------------------------------------------- dùng chung
SUB='Đại số 9 · cơ bản A'
CRUMB=lambda txt:'Lớp › '+txt
def statescreen(code,name,sub,kind,active=None,back=True,trong=None):
    if kind=='tai':
        body='<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:8px"><i class="sk" style="width:40%;height:14px"></i><i class="sk" style="width:100%;height:12px"></i></div>'+sk(4); t='đang tải'; s=sub
    elif kind=='trong':
        body=empty(IC_C,*trong); t='trống'; s=sub
    else:
        body=empty(IC_L,'Bạn không xem được mục này','Giáo viên và trợ giảng chỉ thấy lớp, buổi, học sinh được phân công (R-GV-08, R-GV-09, R-GV-13). Nếu đây là lớp của bạn, hãy liên hệ quản trị viên.','Về trang Hôm nay','Về trang Hôm nay (màn GV-02).'); t='không có quyền'; s=''
    return PP('kg','%s · %s · %s (điện thoại)'%(code,name,t),390,844,phone('kg',name,s,body,back=back,active=active))
def hd(t): return '<b style="display:block;padding:12px 14px 6px">%s</b>'%t
def kv(k,v): return '<div style="display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-bottom:1px solid var(--divider)"><span class="hmt-help" style="margin:0">%s</span><b style="font-size:14px;text-align:right">%s</b></div>'%(k,v)
def trow(main,sub,right,toast): return '<button class="trow" type="button" data-toast="%s"><span style="flex:1;min-width:0"><b style="font-size:14px;display:block">%s</b><span class="hmt-help" style="margin:2px 0 0">%s</span></span>%s%s</button>'%(toast,main,sub,right,NEXT)
def crumb_btn(path): return path
def pcpage(active,crumb,h1,content,title,head='',dlg=''):
    h=pcshell(active,crumb,h1,content,dlg=dlg,extra_head=head).replace('class="kg"','class="k14"',1)
    return PP('k14',title,1440,900,h)
def table(cols,rows,style=''):
    return '<div class="hmt-table-wrap"><table class="hmt-table wrapt" style="width:100%%;%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'%(style,''.join('<th>%s</th>'%c for c in cols),''.join('<tr>%s</tr>'%''.join('<td>%s</td>'%c for c in r) for r in rows))
def mo(t): return '<button class="hmt-btn" type="button" data-toast="%s">Mở</button>'%t

# =============================================================== GV-10 Lớp của tôi
LOP=[('Đại số 9 · cơ bản A','12 học sinh · buổi tiếp theo 28/10 18:00','Đang học'),('Hình 9 · cơ bản A','12 học sinh · buổi tiếp theo 29/10 14:00','Đang học'),('Toán 6 · cơ bản B','9 học sinh · buổi tiếp theo 28/10 08:00','Đang học'),('Toán 7 · nâng cao','8 học sinh · buổi tiếp theo 26/10 19:30','Đang học')]
def lopcard(t,s,tg): return '<button class="hmt-box cardrow" type="button" style="padding:12px" data-toast="Mở lớp (màn GV-11)."><span style="flex:1;min-width:0"><b style="font-size:15px;display:block">%s</b><span class="hmt-help" style="margin:2px 0 0">%s</span></span>%s%s</button>'%(t,s,tag(tg,''),NEXT)
def gv10_dt(): return PP('kg','GV-10 · Lớp của tôi (điện thoại)',390,844,phone('kg','Lớp của tôi','4 lớp được phân công',''.join(lopcard(*l) for l in LOP)+'<span class="hmt-help" style="text-align:center;margin:4px 0">Hết danh sách</span>',active='Lớp'))
def gv10_pc():
    rows=[(('<b>%s</b>'%t),s.split(' · ')[0],s.split('buổi tiếp theo ')[1],tag(tg,''),mo('Mở lớp (màn GV-11).')) for t,s,tg in LOP]
    return pcpage('Lớp','Lớp','Lớp của tôi','<div class="hmt-box" style="padding:0;overflow:hidden">'+table(['Lớp','Sĩ số','Buổi tiếp theo','Tình trạng',''],rows)+'<div class="hmt-help" style="padding:10px 16px;margin:0;border-top:1px solid var(--divider)">4 lớp được phân công. Chỉ thấy lớp của mình (R-GV-08, R-GV-09).</div></div>','GV-10 · Lớp của tôi (laptop)')

# =============================================================== GV-11 Lớp chi tiết
HS=[('Trần Gia Hân','Có mặt 11/12'),('Đỗ Phương Thảo','Có mặt 10/12'),('Bùi Tuệ Minh','Có mặt 9/12'),('Vũ Hải Đăng','Có mặt 11/12')]
BUOI=[('Buổi 5 · 24/10 18:00','Cần hoàn tất','warn'),('Buổi 4 · 21/10 18:00','Done · Đúng hạn','ok'),('Buổi 3 · 17/10 18:00','Done · Trễ hạn 1 giờ','bad')]
def gv11_dt():
    info='<div class="hmt-box" style="padding:12px 14px"><div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><b style="font-size:16px">%s</b>%s</div>'%(SUB,tag('Đang học',''))+kv('Giáo viên','Cô Mai')+kv('Cơ sở','CS1 Nguyễn Chí Thanh')+kv('Sĩ số','12 học sinh')+kv('Buổi tiếp theo','28/10 · 18:00')+'</div>'
    hs='<div class="hmt-box" style="padding:0">'+hd('Học sinh · 12')+''.join(trow(n,s,'','Mở học sinh (màn GV-13).') for n,s in HS)+'<button class="trow" type="button" data-toast="Xem thêm 8 em."><span style="flex:1;color:var(--text-link)">Xem thêm 8 em</span></button></div>'
    lich='<div class="hmt-box" style="padding:12px 14px"><b>Lịch học</b>'+kv('Thứ Tư','18:00–19:30 · P201')+kv('Thứ Bảy','18:00–19:30 · P201')+'</div>'
    ls='<div class="hmt-box" style="padding:0">'+hd('Lịch sử buổi')+''.join(trow(a,'',tag(b,c),'Mở buổi (màn GV-04).') for a,b,c in BUOI)+'</div>'
    kh='<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:8px"><div style="display:flex;justify-content:space-between"><b>Tiến độ khung chương trình</b><b class="hmt-num">5/24 bài</b></div><div style="height:6px;background:var(--bg-subtle);border-radius:3px"><div style="width:21%;height:100%;background:var(--brand-500);border-radius:3px"></div></div><span class="hmt-help" style="margin:0">Bài hiện tại: Phương trình bậc nhất một ẩn</span></div>'
    bt='<div class="hmt-box" style="padding:12px 14px"><b>BTVN gần đây</b>'+kv('Buổi 5 giao','Bài 6 đến bài 10 trang 45')+kv('Buổi 4 giao','Bài 1 đến bài 5 trang 42 · đã chấm 3/3')+'</div>'
    foot='<div style="padding:10px 12px;background:var(--bg-surface);border-top:1px solid var(--divider);display:flex;gap:8px"><button class="hmt-btn" type="button" data-toast="Yêu cầu bổ trợ (màn BUOI-09)." style="flex:1;min-height:48px">Yêu cầu bổ trợ</button><button class="hmt-btn hmt-btn-primary" type="button" data-toast="Tạo ticket (màn GV-14)." style="flex:1;min-height:48px">Tạo ticket</button></div>'
    return PP('kg','GV-11 · Lớp chi tiết (điện thoại)',390,844,phone('kg','Lớp',SUB,info+hs+lich+ls+kh+bt,back=True,foot=foot))
def gv11_pc():
    left='<section style="width:380px;display:flex;flex-direction:column;gap:12px;flex:none">'
    left+='<div class="hmt-box" style="padding:12px 16px"><div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:16px">%s</b>%s</div>'%(SUB,tag('Đang học',''))+kv('Giáo viên','Cô Mai')+kv('Cơ sở','CS1 Nguyễn Chí Thanh')+kv('Sĩ số','12 học sinh')+kv('Buổi tiếp theo','28/10 · 18:00')+'</div>'
    left+='<div class="hmt-box" style="padding:12px 16px"><b>Lịch học</b>'+kv('Thứ Tư','18:00–19:30 · P201')+kv('Thứ Bảy','18:00–19:30 · P201')+'</div>'
    left+='<div class="hmt-box" style="padding:12px 16px;display:flex;flex-direction:column;gap:8px"><div style="display:flex;justify-content:space-between"><b>Tiến độ khung chương trình</b><b class="hmt-num">5/24 bài</b></div><div style="height:6px;background:var(--bg-subtle);border-radius:3px"><div style="width:21%;height:100%;background:var(--brand-500);border-radius:3px"></div></div><span class="hmt-help" style="margin:0">Bài hiện tại: Phương trình bậc nhất một ẩn</span></div></section>'
    hsr=[('<b>%s</b>'%n,s,'<button class="hmt-btn" type="button" data-toast="Mở học sinh (màn GV-13).">Mở</button>') for n,s in HS]
    right='<section style="flex:1;min-width:0;display:flex;flex-direction:column;gap:12px">'
    right+='<div class="hmt-box" style="padding:0;overflow:hidden"><b style="display:block;padding:12px 16px 4px">Học sinh · 12</b>'+table(['Học sinh','Chuyên cần',''],hsr)+'<div class="hmt-help" style="padding:8px 16px;margin:0;border-top:1px solid var(--divider)">Hiện 4 trên 12 em. <button class="hmt-btn-text" type="button" data-toast="Xem thêm 8 em." style="border:0;background:none;color:var(--text-link);cursor:pointer;font:inherit">Xem thêm</button></div></div>'
    right+='<div class="hmt-box" style="padding:0;overflow:hidden"><b style="display:block;padding:12px 16px 4px">Lịch sử buổi</b>'+table(['Buổi','Tình trạng',''],[(a,tag(b,c),mo('Mở buổi (màn GV-04).')) for a,b,c in BUOI])+'</div>'
    right+='<div class="hmt-box" style="padding:12px 16px"><b>BTVN gần đây</b>'+kv('Buổi 5 giao','Bài 6 đến bài 10 trang 45')+kv('Buổi 4 giao','Bài 1 đến bài 5 trang 42 · đã chấm 3/3')+'</div></section>'
    head='<button class="hmt-btn" type="button" data-toast="Yêu cầu bổ trợ (màn BUOI-09).">Yêu cầu bổ trợ</button><button class="hmt-btn hmt-btn-primary" type="button" data-toast="Tạo ticket (màn GV-14).">Tạo ticket</button>'
    return pcpage('Lớp','<button type="button" data-nav="Về Lớp của tôi (màn GV-10)." style="border:0;background:none;padding:0;font:inherit;color:inherit;text-decoration:underline;cursor:pointer">Lớp</button> › '+SUB,'Lớp · '+SUB,'<div style="display:flex;gap:16px;align-items:flex-start">'+left+right+'</div>','GV-11 · Lớp chi tiết (laptop)',head=head)

# =============================================================== GV-12 Việc cần làm
def todo_sec(t,n,rows): return '<b style="font-size:13px;color:var(--text-secondary);margin-top:4px">%s · %d</b>'%(t,n)+rows
def tcard(main,sub,tg,tone,toast): return '<button class="hmt-box cardrow" type="button" style="padding:12px" data-toast="%s"><span style="flex:1;min-width:0"><b style="font-size:14px;display:block">%s</b><span class="hmt-help" style="margin:2px 0 0">%s</span></span>%s%s</button>'%(toast,main,sub,tag(tg,tone),NEXT)
T_BUOI=[('Hình 9 · cơ bản A · Buổi 5','Kết thúc 22/10 15:30 · hạn 22/10 23:30','Quá hạn 47 giờ','bad','Mở buổi (màn GV-04).'),('Hình 9 · cơ bản A · Buổi 6','Kết thúc 15:30 · hạn 23:30','Còn 1 giờ','warn','Mở buổi (màn GV-04).'),('Đại số 9 · cơ bản A · Buổi 5','Kết thúc 19:30 · hạn 25/10 03:30','Còn 5 giờ','warn','Mở buổi (màn GV-04).')]
T_NS=[('Vũ Hải Đăng','Đại số 9 · cơ bản A · BTVN Buổi 3 (17/10)','Nộp sau','warn','Mở bước chấm BTVN (màn GV-08).'),('Bùi Tuệ Minh','Đại số 9 · cơ bản A · BTVN Buổi 4 (21/10) · em vắng buổi chấm, bài chờ cập nhật','Nộp sau','warn','Mở bài nộp sau (màn GV-08).')]
T_TEST=[('Nguyễn Minh Khôi','Kiểm tra đầu vào Toán 9 · làm bài 24/10 09:00','Chờ chấm','warn','Mở phiếu chấm test (màn GV-15).')]
def gv12_dt():
    body=todo_sec('Buổi chưa hoàn tất',3,''.join(tcard(*t) for t in T_BUOI))+todo_sec('Bài Nộp sau chờ cập nhật',2,''.join(tcard(*t) for t in T_NS))+todo_sec('Phiếu test chờ chấm',1,''.join(tcard(*t) for t in T_TEST))
    return PP('kg','GV-12 · Cần làm (điện thoại)',390,844,phone('kg','Cần làm','6 việc, 1 việc đã quá hạn (tính lúc 22:30)',body,active='Cần làm'))
def gv12_pc():
    rows=[('Buổi chưa hoàn tất','<b>%s</b>'%a,b,tag(c,d),mo(e)) for a,b,c,d,e in T_BUOI]+[('Bài Nộp sau','<b>%s</b>'%a,b,tag(c,d),mo(e)) for a,b,c,d,e in T_NS]+[('Phiếu test chờ chấm','<b>%s</b>'%a,b,tag(c,d),mo(e)) for a,b,c,d,e in T_TEST]
    return pcpage('Cần làm','Cần làm','Cần làm','<div class="hmt-box" style="padding:0;overflow:hidden">'+table(['Loại việc','Việc','Chi tiết','Hạn','']  ,rows)+'<div class="hmt-help" style="padding:10px 16px;margin:0;border-top:1px solid var(--divider)">5 việc, sắp theo hạn gần nhất. Chỉ hiện việc của bạn.</div></div>','GV-12 · Cần làm (laptop)')

# =============================================================== GV-13 Học sinh (hồ sơ rút gọn)
BH=[('Buổi 5 · 24/10','Có mặt','ok','Thái độ 4,3 · Kiến thức 4,3 · Vận dụng 4,3','BTVN: Đã chấm (4)'),('Buổi 4 · 21/10','Có mặt','ok','Thái độ 4,0 · Kiến thức 4,7 · Vận dụng 4,0','BTVN: Đã chấm (5)'),('Buổi 3 · 17/10','Đi muộn','warn','Thái độ 3,7 · Kiến thức 4,0 · Vận dụng 4,0','BTVN: Làm chưa xong (3)'),('Buổi 2 · 14/10','Vắng có phép','bad','Không chấm','BTVN: Không áp dụng')]
def gv13_dt():
    top='<div class="hmt-box" style="padding:12px 14px"><div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:16px">Trần Gia Hân</b>%s</div>'%tag('Đang học','')+kv('Lớp',SUB)+kv('Có mặt','3/4 buổi gần đây')+kv('Điểm tiêu chí trung bình','4,1 trên 5')+'</div>'
    items=''.join('<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:4px"><div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:14px">%s</b>%s</div><span class="hmt-help" style="margin:0">%s</span><span class="hmt-help" style="margin:0">%s</span></div>'%(a,tag(b,c),d,e) for a,b,c,d,e in BH)
    note='<span class="hmt-help" style="margin:0 2px">Hồ sơ rút gọn: chỉ điểm danh, điểm tiêu chí, BTVN trong lớp của bạn (R-GV-08).</span>'
    return PP('kg','GV-13 · Học sinh, hồ sơ rút gọn (điện thoại)',390,844,phone('kg','Học sinh',SUB,top+'<b style="font-size:13px;color:var(--text-secondary)">THEO BUỔI</b>'+items+note,back=True))
def gv13_pc():
    left='<section class="hmt-box" style="width:340px;padding:12px 16px;flex:none;align-self:flex-start"><div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:16px">Trần Gia Hân</b>%s</div>'%tag('Đang học','')+kv('Lớp',SUB)+kv('Có mặt','3/4 buổi gần đây')+kv('Điểm tiêu chí trung bình','4,1 trên 5')+'<span class="hmt-help" style="margin:10px 0 0;display:block">Hồ sơ rút gọn: chỉ điểm danh, điểm tiêu chí, BTVN trong lớp của bạn (R-GV-08).</span></section>'
    rows=[('<b>%s</b>'%a,tag(b,c),d,e) for a,b,c,d,e in BH]
    right='<section class="hmt-box" style="flex:1;min-width:0;padding:0;overflow:hidden"><b style="display:block;padding:12px 16px 4px">Theo buổi</b>'+table(['Buổi','Điểm danh','Điểm tiêu chí','BTVN'],rows)+'</section>'
    return pcpage('Lớp','<button type="button" data-nav="Về lớp (màn GV-11)." style="border:0;background:none;padding:0;font:inherit;color:inherit;text-decoration:underline;cursor:pointer">'+SUB+'</button> › Học sinh','Trần Gia Hân','<div style="display:flex;gap:16px;align-items:flex-start">'+left+right+'</div>','GV-13 · Học sinh, hồ sơ rút gọn (laptop)')

# =============================================================== GV-14 Ticket
def sel(id_,label,opts,attrs='',req=False):
    return '<div class="fld"><label for="%s">%s%s</label><select id="%s" class="sel" %s>%s</select></div>'%(id_,label,' <span class="hmt-req">*</span>' if req else '',id_,attrs,''.join('<option>%s</option>'%o for o in opts))
def ticket_form():
    return ('<div style="display:flex;flex-direction:column;gap:12px">'
      '<div class="fld"><label>Loại ticket <span class="hmt-req">*</span></label><div class="sg" data-pick data-type role="group" aria-label="Loại ticket"><button type="button" data-v="dn" aria-pressed="true">Đề nghị</button><button type="button" data-v="kn" aria-pressed="false">Khiếu nại</button></div></div>'
      +sel('tk-lop','Lớp',['Đại số 9 · cơ bản A','Hình 9 · cơ bản A','Toán 6 · cơ bản B','Toán 7 · nâng cao'],req=True)
      +sel('tk-hs','Học sinh',['Trần Gia Hân','Đỗ Phương Thảo','Bùi Tuệ Minh','Vũ Hải Đăng'],req=True)
      +sel('tk-grp','Nhóm',['Chuyển lớp','Đổi lịch học','Bảo lưu','Dừng học'],'data-grp',True)
      +sel('tk-sub','Nhóm con',['Đổi giờ học','Đổi trình độ','Đổi giáo viên','Khác môn'],'data-sub',True)
      +'<div class="fld"><label for="tk-desc">Mô tả <span class="hmt-req">*</span></label><textarea id="tk-desc" class="hmt-textarea" data-desc placeholder="Mô tả ngắn gọn việc cần xử lý"></textarea><span class="errt" data-descerr style="display:none">Mô tả là bắt buộc.</span></div>'
      '<span class="hmt-help" style="margin:0">Giáo viên chỉ tạo ticket. Cơ sở xử lý và duyệt (R-CS-10). Danh mục nhóm là ví dụ, danh mục thật nạp theo R-CS-03, R-CS-04.</span></div>')
TICKETS=[('DN-CS1-2610-0012','Đề nghị · Đổi lịch học · Dời một buổi','Đỗ Phương Thảo','Mới',''),('DN-CS1-2610-0009','Đề nghị · Đổi lịch học · Xin học bù','Bùi Tuệ Minh','Đã duyệt','ok'),('KN-CS1-2610-0003','Khiếu nại · Phương pháp giảng dạy · BTVN nhiều hoặc ít','Trần Gia Hân','Đang xác minh','warn')]
def tkrow(c,t,hs,st,tone): return '<button class="hmt-box cardrow" type="button" style="padding:12px" data-open="tk"><span style="flex:1;min-width:0"><b style="font-size:14px;display:block">%s</b><span class="hmt-help" style="margin:2px 0 0">%s · %s</span></span>%s%s</button>'%(c,t,hs,tag(st,tone),NEXT)
def tk_dlg(w):
    return ('<div class="hmt-scrim" data-dlg="tk" style="position:absolute;inset:0;z-index:50;align-items:center;justify-content:center;padding:0;display:none"><div class="hmt-dialog" role="dialog" aria-label="Ticket DN-CS1-2610-0012" style="width:%dpx;flex:0 0 %dpx;max-width:calc(100%% - 24px)"><div class="hmt-dialog-h"><h2>DN-CS1-2610-0012</h2><button class="hmt-iconbtn x" type="button" aria-label="Đóng" data-close="1">%s</button></div>'
      '<div class="hmt-dialog-b">'%(w,w,X)+kv('Loại','Đề nghị · Đổi lịch học · Dời một buổi')+kv('Học sinh','Đỗ Phương Thảo')+kv('Lớp',SUB)+kv('Trạng thái','Mới')+kv('Người phụ trách','Chưa phân công')+kv('Hạn phản hồi','25/10 10:00')
      +'<p style="margin:10px 0 0;font-size:13.5px;line-height:1.5">Mô tả: Em xin dời buổi 28/10 sang 29/10 vì trùng lịch thi.</p><p class="hmt-help" style="margin:10px 0 0">Chỉ xem. Giáo viên không duyệt, không đổi trạng thái (R-CS-10).</p></div><div class="hmt-dialog-f"><button class="hmt-btn hmt-btn-primary" type="button" data-close="1">Đóng</button></div></div></div>')
def gv14_dt():
    pills='<div class="hmt-pills" role="group" aria-label="Chọn việc" style="align-self:flex-start"><button type="button" data-vw="tao" aria-pressed="true">Tạo ticket</button><button type="button" data-vw="ds" aria-pressed="false">Ticket lớp tôi · 3</button></div>'
    tao='<div data-vpanel="tao" class="hmt-box" style="padding:12px 14px">'+ticket_form()+'</div>'
    ds='<div data-vpanel="ds" style="display:none;flex-direction:column;gap:10px">'+''.join(tkrow(*t) for t in TICKETS)+'<span class="hmt-help" style="margin:0 2px">Chỉ hiện ticket trong lớp của bạn (R-CS-10).</span></div>'
    foot=savefoot('Tạo ticket','Đã tạo ticket. Cơ sở sẽ xử lý.','Bấm Tạo mới gửi. Không tự lưu.').replace('data-save="1"','data-save="1" data-needdesc="1"')
    h=backfix(phone('kg','Ticket',SUB,pills+tao+ds,back=True,foot=foot))
    return PP('kg','GV-14 · Tạo ticket và ticket lớp tôi (điện thoại)',390,844,with_dlg(with_dlg(h,roi(340)),tk_dlg(340)))
def gv14_pc():
    left='<section class="hmt-box" style="width:420px;flex:none;padding:16px;align-self:flex-start"><b style="font-size:16px;display:block;margin-bottom:12px">Tạo ticket</b>'+ticket_form()+'</section>'
    rows=[('<b>%s</b>'%c,t,hs,tag(st,tone),'<button class="hmt-btn" type="button" data-open="tk">Xem</button>') for c,t,hs,st,tone in TICKETS]
    right='<section class="hmt-box" style="flex:1;min-width:0;padding:0;overflow:hidden"><b style="display:block;padding:12px 16px 4px">Ticket lớp tôi · 3</b>'+table(['Mã','Loại · nhóm','Học sinh','Trạng thái',''],rows)+'<div class="hmt-help" style="padding:10px 16px;margin:0;border-top:1px solid var(--divider)">Chỉ hiện ticket trong lớp của bạn (R-CS-10).</div></section>'
    head=DIRTY+'<button class="hmt-btn hmt-btn-primary" type="button" data-save="1" data-needdesc="1" data-ok="Đã tạo ticket. Cơ sở sẽ xử lý.">Tạo ticket</button>'
    return pcpage('Lớp',CRUMB('Ticket'),'Ticket · '+SUB,'<div style="display:flex;gap:16px;align-items:flex-start">'+left+right+'</div>','GV-14 · Tạo ticket và ticket lớp tôi (laptop)',head=head,dlg=roi(460)+tk_dlg(520))

# =============================================================== GV-15 Chấm kiểm tra đầu vào (tối giản GĐ1, QĐ-Đ25)
def test_info(done=False):
    st=tag('Hoàn thành','ok').replace('class="hmt-tag','data-status class="hmt-tag',1) if done else tag('Chờ GV chấm','warn').replace('class="hmt-tag','data-status class="hmt-tag',1)
    return ('<div class="hmt-box" style="padding:12px 14px"><div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:16px">Nguyễn Minh Khôi</b>%s</div>'%st
      +kv('Môn, khối','Toán 9')+kv('Hình thức','Offline')+kv('Cấp độ đề','Cơ bản')+kv('Làm bài','24/10 · 09:00 · P305')+'</div>')
def banner(show):
    return '<div class="hmt-alert hmt-alert-info" data-banner role="alert" style="%s">%s<span><b>Đã nộp kết quả cho sale.</b> Phiếu đã Hoàn thành, chỉ xem. Sửa sau khi Hoàn thành do người phụ trách làm bên CRM (R-CRM-21).</span></div>'%('' if show else 'display:none',IC_I.replace('hmt-ic-lg',''))
def test_form(ro=False):
    d=' disabled' if ro else ''
    def pill(g,items,sel):
        return '<div class="sg" data-pick data-grp15="%s" role="group">'%g+''.join('<button type="button" data-v="%s" aria-pressed="%s"%s>%s</button>'%(v,'true' if v==sel else 'false',d,l) for v,l in items)+'</div>'
    return ('<div style="display:flex;flex-direction:column;gap:12px">'
      '<div class="fld"><label for="sc">Điểm (0 đến 10) <span class="hmt-req">*</span></label><input id="sc" class="sel" data-score10 inputmode="decimal" placeholder="Ví dụ 7,5" style="max-width:140px" value="%s"%s><span class="errt" data-scerr style="display:none">Nhập điểm từ 0 đến 10, một chữ số thập phân.</span></div>'%('8,5' if ro else '',d)
      +'<div class="fld"><label>Trình độ đề xuất <span class="hmt-req">*</span></label>'+pill('td',[(x,x) for x in 'SABC'],'A' if ro else None)+'<span class="errt" data-err-td style="display:none">Chọn trình độ đề xuất.</span></div>'
      +'<div class="fld"><label>Phân loại đề xuất <span class="hmt-req">*</span></label>'+pill('pl',[('CB','Cơ bản'),('NC','Nâng cao')],'CB' if ro else None)+'<span class="errt" data-err-pl style="display:none">Chọn phân loại đề xuất.</span></div>'
      +'<div class="fld"><label for="lop-de">Lớp đề xuất (không bắt buộc)</label><select id="lop-de" class="sel"%s>%s</select></div>'%(d,''.join('<option%s>%s</option>'%(' selected' if (ro and o.startswith('Đại số')) else '',o) for o in ['Chưa đề xuất','Đại số 9 · cơ bản A','Hình 9 · cơ bản A','Toán 9 · nâng cao']))
      +'<div class="fld"><label for="nx">Nhận xét</label><textarea id="nx" class="hmt-textarea"%s placeholder="Nhận xét về bài làm">%s</textarea></div></div>'%(d,'Nắm tốt phần đại số, cần luyện thêm hình học.' if ro else ''))
def gv15_dt(ro=False):
    if ro:
        body=banner(True)+test_info(True)+'<div class="hmt-box" style="padding:12px 14px">'+test_form(True)+'</div>'
        foot='<div class="hmt-help" style="padding:12px;text-align:center;background:var(--bg-surface);border-top:1px solid var(--divider);margin:0">Phiếu đã Hoàn thành: chỉ xem.</div>'
        h=phone('kg','Chấm kiểm tra đầu vào','Phiếu đã nộp cho sale',body,back=True,foot=foot)
        return PP('kg','GV-15 · Chấm kiểm tra đầu vào · đã nộp, chỉ xem (điện thoại)',390,844,h)
    body=banner(False)+test_info()+'<div class="hmt-box" style="padding:12px 14px">'+test_form()+'</div>'
    foot=('<div data-foot style="padding:10px 12px 12px;background:var(--bg-surface);border-top:1px solid var(--divider)"><div style="display:flex;gap:8px"><button class="hmt-btn hmt-btn-lg" type="button" data-save="1" data-ok="Đã lưu nháp." style="flex:1;min-height:48px">Lưu</button>'
          '<button class="hmt-btn hmt-btn-primary hmt-btn-lg" type="button" data-submit="1" style="flex:1;min-height:48px">Trả về sale</button></div>'
          '<span class="hmt-help" style="display:block;text-align:center;margin:6px 0 0">%sLưu chỉ lưu nháp. Trả về sale là nộp kết quả, cần đủ điểm, trình độ, phân loại.</span></div>')%DIRTY.replace('margin:0;display:none','margin:0 6px 0 0;display:none')
    h=backfix(phone('kg','Chấm kiểm tra đầu vào','Phiếu được giao cho tôi',body,back=True,foot=foot))
    return PP('kg','GV-15 · Chấm kiểm tra đầu vào (điện thoại)',390,844,with_dlg(h,roi(340)))
def gv15_pc(ro=False):
    left='<section style="width:380px;flex:none;align-self:flex-start">'+test_info(ro)+'</section>'
    right='<section class="hmt-box" style="flex:1;min-width:0;padding:16px"><b style="font-size:16px;display:block;margin-bottom:12px">Kết quả</b>'+(banner(True) if ro else banner(False))+('<div style="height:12px"></div>' if ro else '')+test_form(ro)+'</section>'
    head='' if ro else DIRTY+'<span data-foot style="display:flex;gap:8px"><button class="hmt-btn" type="button" data-save="1" data-ok="Đã lưu nháp.">Lưu</button><button class="hmt-btn hmt-btn-primary" type="button" data-submit="1">Trả về sale</button></span>'
    crumb='<button type="button" data-nav="Về Cần làm (màn GV-12)." style="border:0;background:none;padding:0;font:inherit;color:inherit;text-decoration:underline;cursor:pointer">Cần làm</button> › Chấm kiểm tra đầu vào'
    return pcpage('Cần làm',crumb,'Chấm kiểm tra đầu vào · Nguyễn Minh Khôi','<div style="display:flex;gap:16px;align-items:flex-start">'+left+right+'</div>','GV-15 · Chấm kiểm tra đầu vào · %s(laptop)'%('đã nộp, chỉ xem ' if ro else ''),head=head,dlg=roi(460))

def build():
    F={}
    F['GV10_dt']=gv10_dt();F['GV10_pc']=gv10_pc()
    F['GV10_trong']=statescreen('GV-10','Lớp của tôi','','trong','Lớp',False,('Bạn chưa được phân công lớp nào','Khi có lớp được phân công, lớp sẽ hiện ở đây (R-GV-08, R-GV-09).','Về trang Hôm nay','Về trang Hôm nay (màn GV-02).'))
    F['GV10_tai']=statescreen('GV-10','Lớp của tôi','4 lớp được phân công','tai','Lớp',False);F['GV10_quyen']=statescreen('GV-10','Lớp của tôi','','quyen','Lớp',False)
    F['GV11_dt']=gv11_dt();F['GV11_pc']=gv11_pc()
    F['GV11_trong']=statescreen('GV-11','Lớp',SUB,'trong',None,True,('Lớp chưa có học sinh và chưa có buổi','Học sinh và buổi sẽ hiện khi lớp được xếp. Liên hệ cơ sở nếu cần.','Về Lớp của tôi','Về Lớp của tôi (màn GV-10).'))
    F['GV11_tai']=statescreen('GV-11','Lớp',SUB,'tai');F['GV11_quyen']=statescreen('GV-11','Lớp','','quyen')
    F['GV12_dt']=gv12_dt();F['GV12_pc']=gv12_pc()
    F['GV12_trong']=statescreen('GV-12','Cần làm','','trong','Cần làm',False,('Bạn đã làm hết việc','Không có buổi chưa hoàn tất, bài Nộp sau hay phiếu test chờ chấm.','Về trang Hôm nay','Về trang Hôm nay (màn GV-02).'))
    F['GV12_tai']=statescreen('GV-12','Cần làm','','tai','Cần làm',False);F['GV12_quyen']=statescreen('GV-12','Cần làm','','quyen','Cần làm',False)
    F['GV13_dt']=gv13_dt();F['GV13_pc']=gv13_pc()
    F['GV13_trong']=statescreen('GV-13','Học sinh','Đại số 9 · cơ bản A','trong',None,True,('Em chưa có buổi nào trong lớp','Em mới vào lớp, điểm danh và điểm sẽ hiện sau buổi đầu tiên.','Về lớp','Về lớp (màn GV-11).'))
    F['GV13_tai']=statescreen('GV-13','Học sinh',SUB,'tai');F['GV13_quyen']=statescreen('GV-13','Học sinh','','quyen')
    F['GV14_dt']=gv14_dt();F['GV14_pc']=gv14_pc()
    F['GV14_trong']=statescreen('GV-14','Ticket',SUB,'trong',None,True,('Chưa có ticket nào trong lớp của bạn','Ticket bạn tạo và ticket của các lớp bạn dạy sẽ hiện ở đây (R-CS-10).','Tạo ticket','Chuyển sang: Tạo ticket'))
    F['GV14_tai']=statescreen('GV-14','Ticket',SUB,'tai');F['GV14_quyen']=statescreen('GV-14','Ticket','','quyen')
    F['GV15_dt']=gv15_dt();F['GV15_pc']=gv15_pc();F['GV15_xong_dt']=gv15_dt(True);F['GV15_xong_pc']=gv15_pc(True)
    F['GV15_trong']=statescreen('GV-15','Chấm kiểm tra đầu vào','','trong',None,True,('Phiếu này không còn chờ bạn chấm','Phiếu đã được chấm xong, đã huỷ hoặc đã giao người khác.','Về Cần làm','Về Cần làm (màn GV-12).'))
    F['GV15_tai']=statescreen('GV-15','Chấm kiểm tra đầu vào','Phiếu được giao cho tôi','tai');F['GV15_quyen']=statescreen('GV-15','Chấm kiểm tra đầu vào','','quyen')
    return F
if __name__=='__main__':
    F=build()
    for k,v in F.items(): open(K.OUT+k+'.dc.html','w',encoding='utf-8').write(v)
    print('ok',len(F))
