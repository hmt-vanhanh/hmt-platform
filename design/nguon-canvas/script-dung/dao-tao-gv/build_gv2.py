# -*- coding: utf-8 -*-
# Đợt 2 cổng Giáo viên: GV-01..04, GV-09. Dựng từ bộ khuôn KG (đã duyệt).
import sys,os,io,contextlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build_khuon as K
from build_khuon import ic,I,TABS,page,phone,tabbar
K.CSS=K.CSS+('.sk{display:block;border-radius:6px;background:linear-gradient(90deg,var(--bg-subtle) 25%,var(--divider) 37%,var(--bg-subtle) 63%);background-size:400% 100%;animation:skm 1.4s ease infinite}@keyframes skm{0%{background-position:100% 50%}100%{background-position:0 50%}}'
 '.rail{width:72px;background:var(--neutral-900,#211C16);display:flex;flex-direction:column;gap:6px;padding:12px 10px;color:#fff;box-sizing:border-box}.rail.wide{width:208px}.rail button{display:flex;align-items:center;gap:12px;min-height:44px;padding:0 12px;border:0;border-radius:8px;background:transparent;color:#fff;font:inherit;font-size:14px;cursor:pointer;justify-content:center}.rail.wide button{justify-content:flex-start}.rail button[aria-current=page]{background:rgba(255,255,255,.16)}.rail span.l{display:none}.rail.wide span.l{display:inline}'
 '.wk{position:relative;border-left:1px solid var(--divider)}.blk{position:absolute;left:3px;right:3px;border-radius:6px;border:0;border-left:4px solid var(--brand-500);background:var(--brand-50,#FDF1EA);padding:4px 6px;text-align:left;font:inherit;font-size:12px;cursor:pointer;color:inherit;overflow:hidden}'
 '.mday{min-height:78px;border:1px solid var(--divider);padding:6px;font-size:12px;background:var(--bg-surface)}.dstrip button[aria-pressed=true]{background:var(--brand-500);color:#fff;border-color:var(--brand-500)}')
TAGS={'ok':'hmt-tag-success','warn':'hmt-tag-warning','bad':'hmt-tag-danger','':''}
def tag(t,tone=''): return '<span class="hmt-tag %s">%s</span>'%(TAGS[tone],t)
def empty(icon,title,txt,btn,toast):
    return '<div class="hmt-box hmt-empty" style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:32px 16px;text-align:center;margin:8px 0"><span style="color:var(--text-secondary)">%s</span><b style="color:var(--text-primary);font-size:15px">%s</b><span class="hmt-help" style="margin:0">%s</span><button class="hmt-btn hmt-btn-primary" type="button" data-toast="%s">%s</button></div>'%(icon,title,txt,toast,btn)
IC_I=ic('<circle cx="12" cy="12" r="10" /><path d="M12 8v4" /><path d="M12 16h.01" />','hmt-ic hmt-ic-lg')
IC_L=ic('<rect width="18" height="11" x="3" y="11" rx="2" ry="2" /><path d="M7 11V7a5 5 0 0 1 10 0v4" />','hmt-ic hmt-ic-lg')
IC_C=ic('<rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>','hmt-ic hmt-ic-lg')
def sk(n=3,h=64):
    return '<div aria-busy="true" aria-label="Đang tải" style="display:flex;flex-direction:column;gap:10px">'+''.join('<div class="hmt-box" style="padding:12px;display:flex;flex-direction:column;gap:8px"><i class="sk" style="width:60%%;height:16px"></i><i class="sk" style="width:85%%;height:12px"></i></div>' for _ in range(n))+'</div>'
# ---------- khung máy tính
def pcshell(active,crumb,h1,content,dlg='',extra_head=''):
    rail='<aside class="rail" aria-label="Menu cổng giáo viên"><button type="button" aria-label="Mở rộng hoặc thu gọn menu" data-rail="1" style="margin-bottom:8px">'+ic('<path d="M3 6h18M3 12h18M3 18h18"/>')+'<span class="l">Thu gọn</span></button>'+''.join('<button type="button" aria-label="%s" data-nav="Chuyển sang: %s"%s>%s<span class="l">%s</span></button>'%(n,n,' aria-current="page"' if n==active else '',ic(I[i]),n) for n,i in TABS)+'</aside>'
    top=('<div style="padding:14px 24px;background:var(--bg-surface);border-bottom:1px solid var(--divider);display:flex;align-items:center;gap:16px"><div style="flex:1;min-width:0"><div class="hmt-help" style="margin:0">%s</div><h1 style="font-family:var(--font-heading);font-size:22px;margin:4px 0 0">%s</h1></div>%s<span class="hmt-help" style="margin:0;text-align:right">Cô Mai · Giáo viên<br>CS1 Nguyễn Chí Thanh</span></div>')%(crumb,h1,extra_head)
    return '<div class="kg" style="width:1440px;height:900px;display:flex;background:var(--bg-page);overflow:hidden;position:relative">'+rail+'<main style="flex:1;min-width:0;display:flex;flex-direction:column">'+top+'<div style="flex:1;min-height:0;overflow:auto;padding:16px 24px">'+content+'</div></main>'+dlg+'</div>'
EXTRA_PC=r"""
    // Ô nhập có giá trị ban đầu: đặt bằng script, không dùng thuộc tính value (khung dựng bằng React sẽ khoá ô có value, gõ không đổi được)
    root.querySelectorAll('input[data-val]').forEach(i => { i.value = i.getAttribute('data-val'); });
    root.addEventListener('click', ev => { const r = ev.target.closest('[data-rail]'); if (r) { root.querySelector('.rail').classList.toggle('wide'); return; }
      const nv = ev.target.closest('[data-nav]'); if (nv) { if (nv.closest('.rail')) { root.querySelectorAll('.rail button').forEach(x => x.removeAttribute('aria-current')); nv.setAttribute('aria-current', 'page'); } toast(nv.getAttribute('data-nav')); return; }
      const dv = ev.target.closest('[data-day]'); if (dv) { root.querySelectorAll('[data-day]').forEach(b => b.setAttribute('aria-pressed', 'false')); dv.setAttribute('aria-pressed', 'true'); root.querySelectorAll('[data-panel]').forEach(p => { p.style.display = p.getAttribute('data-panel') === dv.getAttribute('data-day') ? '' : 'none'; }); return; }
      const vb = ev.target.closest('[data-vw]'); if (vb) { root.querySelectorAll('[data-vw]').forEach(b => b.setAttribute('aria-pressed', 'false')); vb.setAttribute('aria-pressed', 'true'); root.querySelectorAll('[data-vpanel]').forEach(p => { p.style.display = p.getAttribute('data-vpanel') === vb.getAttribute('data-vw') ? '' : 'none'; }); } });
"""
def P(root,title,w,h,inner): return page(root,title,w,h,inner,EXTRA_PC)
# ---------- hộp thoại GV-09
def gv09d(w,kind,openit=True):
    chk=lambda ok,t,sub='':'<li style="display:flex;gap:8px;align-items:flex-start;padding:6px 0"><span style="color:%s;flex:none">%s</span><span style="font-size:13.5px"><b>%s</b>%s</span></li>'%('var(--success-600,#2E7D32)' if ok else 'var(--danger-600,#C62828)',ic('<path d="M20 6 9 17l-5-5"/>' if ok else '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>'),t,('<br><span class="hmt-help" style="margin:0">%s</span>'%sub) if sub else '')
    x=ic('<path d="M18 6 6 18"/><path d="m6 6 12 12"/>')
    head='<div class="hmt-scrim" data-dlg="gv09" style="position:absolute;inset:0;z-index:50;align-items:center;justify-content:center;padding:0;display:%s"><div class="hmt-dialog" role="dialog" aria-label="Kiểm còn thiếu" style="width:%dpx;flex:0 0 %dpx;max-width:calc(100%% - 24px)"><div class="hmt-dialog-h"><h2>Kiểm còn thiếu</h2><button class="hmt-iconbtn x" type="button" aria-label="Đóng" data-close="1">%s</button></div>'%('flex' if openit else 'none',w,w,x)
    if kind=='thieu':
        return (head+'<div class="hmt-dialog-b"><div class="hmt-alert hmt-alert-warning" role="alert">'+ic('<path d="M12 9v4"/><path d="M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>')+'<span><b>Chưa đủ bốn bước.</b> Còn thiếu các mục dưới đây (R-GV-04, R-GIO-06).</span></div>'
         '<ul style="margin:10px 0 0;padding:0;list-style:none">'+chk(True,'Điểm danh','4/4 em đã có trạng thái')+chk(True,'Nội dung buổi và BTVN','3 dòng nội dung · BTVN đã nhập')+chk(False,'Chấm nhận xét','Chưa đủ: Đỗ Phương Thảo, Vũ Hải Đăng (em có mặt cần đủ điểm và lời nhắn)')+chk(False,'Chấm BTVN buổi trước','Chưa chấm: 3 em có mặt')+'</ul>'
         '<p class="hmt-help" style="margin:10px 0 0">Khi lưu xong mục cuối cùng, hệ thống tự đóng dấu Đúng hạn hoặc Trễ hạn. Hạn: 25/10 03:30, 8 giờ sau khi buổi kết thúc (R-GV-05).</p></div>'
         '<div class="hmt-dialog-f"><button class="hmt-btn" type="button" data-toast="Mở bước chấm nhận xét (màn GV-07).">Mở bước chấm nhận xét</button><button class="hmt-btn hmt-btn-primary" type="button" data-close="1">Quay lại các bước</button></div></div></div>')
    ses={'dung':('Đại số 9 · cơ bản A · Buổi 5','19:30','25/10 03:30','24/10 22:10',False,''),'tre':('Đại số 9 · cơ bản A · Buổi 5','19:30','25/10 03:30','25/10 06:00',True,'2,5 giờ'),'tre_hinh':('Hình 9 · cơ bản A · Buổi 6','15:30','24/10 23:30','25/10 02:00',True,'2,5 giờ')}[kind]
    n,kt,han,luc,tre,gio=ses
    tg=tag('Trễ hạn · '+gio,'bad') if tre else tag('Đúng hạn','ok')
    return (head+'<div class="hmt-dialog-b"><div class="hmt-alert hmt-alert-info" role="alert">'+ic('<path d="M20 6 9 17l-5-5"/>')+'<span><b>Đủ bốn bước.</b> Dấu thời hạn đã đóng tự động, một lần, không đổi được (R-GV-05).</span></div>'
     '<ul style="margin:10px 0 0;padding:0;list-style:none">'+chk(True,'Điểm danh','4/4 em đã có trạng thái')+chk(True,'Nội dung buổi và BTVN','3 dòng nội dung · BTVN đã nhập')+chk(True,'Chấm nhận xét','3/3 em có mặt đủ điểm và lời nhắn')+chk(True,'Chấm BTVN buổi trước','3/3 em có mặt có trạng thái (R-GV-11)')+'</ul>'
     '<div style="margin-top:12px;padding:12px;border:1px solid var(--divider);border-radius:8px;display:flex;flex-direction:column;gap:6px"><div>'+tg+'</div><span class="hmt-help" style="margin:0">%s · kết thúc %s · hạn %s</span><span class="hmt-help" style="margin:0">Dấu đóng tự động lúc <b>%s</b>, khi lưu mục cuối cùng.</span></div></div>'%(n,kt,han,luc)+
     '<div class="hmt-dialog-f"><button class="hmt-btn hmt-btn-primary" type="button" data-close="1">Đóng</button></div></div></div>')

def gv09d3(w,kind,done=False):
    """Hộp thoại Kiểm còn thiếu cho buổi chỉ còn ba bước (R-GIO-06): buổi trước không giao BTVN (kind khong) hoặc buổi đầu của lớp (kind dau). Không liệt kê bước 4."""
    chk=lambda ok,t,sub='':'<li style="display:flex;gap:8px;align-items:flex-start;padding:6px 0"><span style="color:%s;flex:none">%s</span><span style="font-size:13.5px"><b>%s</b>%s</span></li>'%('var(--success-600,#2E7D32)' if ok else 'var(--danger-600,#C62828)',ic('<path d="M20 6 9 17l-5-5"/>' if ok else '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>'),t,('<br><span class="hmt-help" style="margin:0">%s</span>'%sub) if sub else '')
    x=ic('<path d="M18 6 6 18"/><path d="m6 6 12 12"/>')
    why='Buổi trước không giao BTVN' if kind=='khong' else 'Buổi đầu của lớp, chưa có buổi trước'
    head='<div class="hmt-scrim" data-dlg="gv09" style="position:absolute;inset:0;z-index:50;align-items:center;justify-content:center;padding:0;display:none"><div class="hmt-dialog" role="dialog" aria-label="Kiểm còn thiếu" style="width:%dpx;flex:0 0 %dpx;max-width:calc(100%% - 24px)"><div class="hmt-dialog-h"><h2>Kiểm còn thiếu</h2><button class="hmt-iconbtn x" type="button" aria-label="Đóng" data-close="1">%s</button></div>'%(w,w,x)
    body2='3 dòng nội dung · Không giao BTVN' if kind=='khong' else '3 dòng nội dung · BTVN đã nhập'
    if not done:
        return (head+'<div class="hmt-dialog-b"><div class="hmt-alert hmt-alert-warning" role="alert">'+ic('<path d="M12 9v4"/><path d="M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>')+'<span><b>Chưa đủ ba bước.</b> Còn thiếu mục dưới đây (R-GV-04, R-GIO-06).</span></div>'
          '<ul style="margin:10px 0 0;padding:0;list-style:none">'+chk(True,'Điểm danh','4/4 em đã có trạng thái')+chk(True,'Nội dung buổi và BTVN',body2)+chk(False,'Chấm nhận xét','Chưa đủ: Đỗ Phương Thảo, Vũ Hải Đăng (em có mặt cần đủ điểm và lời nhắn)')+'</ul>'
          '<p class="hmt-help" style="margin:10px 0 0">%s nên không có bước chấm BTVN: không đòi và không chặn dấu thời hạn. Khi lưu xong mục cuối cùng, hệ thống tự đóng dấu Đúng hạn hoặc Trễ hạn (R-GV-05).</p></div>'%why+
          '<div class="hmt-dialog-f"><button class="hmt-btn" type="button" data-toast="Mở bước chấm nhận xét (màn GV-07).">Mở bước chấm nhận xét</button><button class="hmt-btn hmt-btn-primary" type="button" data-close="1">Quay lại các bước</button></div></div></div>')
    n,kt,han,luc=('Đại số 9 · cơ bản A · Buổi 5','19:30','25/10 03:30','24/10 22:10') if kind=='khong' else ('Đại số 9 · cơ bản A · Buổi 1','19:30','11/10 03:30','10/10 21:10')
    return (head+'<div class="hmt-dialog-b"><div class="hmt-alert hmt-alert-info" role="alert">'+ic('<path d="M20 6 9 17l-5-5"/>')+'<span><b>Đủ ba bước.</b> Dấu thời hạn đã đóng tự động, một lần, không đổi được (R-GV-05).</span></div>'
      '<ul style="margin:10px 0 0;padding:0;list-style:none">'+chk(True,'Điểm danh','4/4 em đã có trạng thái')+chk(True,'Nội dung buổi và BTVN',body2)+chk(True,'Chấm nhận xét','3/3 em có mặt đủ điểm và lời nhắn')+'</ul>'
      '<div style="margin-top:12px;padding:12px;border:1px solid var(--divider);border-radius:8px;display:flex;flex-direction:column;gap:6px"><div>'+tag('Đúng hạn','ok')+'</div><span class="hmt-help" style="margin:0">%s · kết thúc %s · hạn %s</span><span class="hmt-help" style="margin:0">Dấu đóng tự động lúc <b>%s</b>, khi lưu mục cuối cùng. Bước 4 bỏ qua: %s.</span></div></div>'%(n,kt,han,luc,why[0].lower()+why[1:])+
      '<div class="hmt-dialog-f"><button class="hmt-btn hmt-btn-primary" type="button" data-close="1">Đóng</button></div></div></div>')
def gv09d_btvn(w):
    """Kiểm còn thiếu khi chưa chọn BTVN giao mới và chưa tích không giao (bước 2 chưa Xong)."""
    chk=lambda ok,t,sub='':'<li style="display:flex;gap:8px;align-items:flex-start;padding:6px 0"><span style="color:%s;flex:none">%s</span><span style="font-size:13.5px"><b>%s</b>%s</span></li>'%('var(--success-600,#2E7D32)' if ok else 'var(--danger-600,#C62828)',ic('<path d="M20 6 9 17l-5-5"/>' if ok else '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>'),t,('<br><span class="hmt-help" style="margin:0">%s</span>'%sub) if sub else '')
    x=ic('<path d="M18 6 6 18"/><path d="m6 6 12 12"/>')
    head='<div class="hmt-scrim" data-dlg="gv09" style="position:absolute;inset:0;z-index:50;align-items:center;justify-content:center;padding:0;display:flex"><div class="hmt-dialog" role="dialog" aria-label="Kiểm còn thiếu" style="width:%dpx;flex:0 0 %dpx;max-width:calc(100%% - 24px)"><div class="hmt-dialog-h"><h2>Kiểm còn thiếu</h2><button class="hmt-iconbtn x" type="button" aria-label="Đóng" data-close="1">%s</button></div>'%(w,w,x)
    return (head+'<div class="hmt-dialog-b"><div class="hmt-alert hmt-alert-warning" role="alert">'+ic('<path d="M12 9v4"/><path d="M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>')+'<span><b>Chưa đủ bốn bước.</b> Còn thiếu các mục dưới đây (R-GV-04, R-GIO-06).</span></div>'
      '<ul style="margin:10px 0 0;padding:0;list-style:none">'+chk(True,'Điểm danh','4/4 em đã có trạng thái')+chk(False,'Nội dung buổi và BTVN','3 dòng nội dung đã nhập')+chk(False,'BTVN giao mới','Nhập BTVN giao mới hoặc tích Buổi này không giao BTVN')+chk(False,'Chấm nhận xét','Chưa chấm: 3 em có mặt')+chk(False,'Chấm BTVN buổi trước','Chưa chấm: 3 em có mặt')+'</ul></div>'
      '<div class="hmt-dialog-f"><button class="hmt-btn" type="button" data-toast="Mở bước nội dung buổi và BTVN (màn GV-06).">Mở bước nội dung và BTVN</button><button class="hmt-btn hmt-btn-primary" type="button" data-close="1">Quay lại các bước</button></div></div></div>')
# ---------- GV-04
def stepcard(i,t,s,tag_,tone,dis=False):
    return '<button class="hmt-box cardrow" type="button" style="padding:12px%s" data-toast="%s"><span style="width:28px;height:28px;border-radius:14px;background:var(--bg-subtle);display:flex;align-items:center;justify-content:center;font-weight:600">%d</span><span style="flex:1;min-width:0"><b style="font-size:15px;display:block">%s</b><span class="hmt-help" style="margin:2px 0 0">%s</span></span>%s%s</button>'%(';opacity:.6' if dis else '','Chưa mở được: chờ chốt danh sách (R-GIO-02).' if dis else 'Mở bước: %s (màn GV-0%d).'%(t,i+4),i,t,s,tag(tag_,tone),ic(I['next']))
STEPS_DOING=[('Điểm danh','4/4 em đã điểm danh','Xong','ok'),('Nội dung buổi và BTVN','3 dòng nội dung · BTVN đã nhập','Xong','ok'),('Chấm nhận xét từng em','1/3 em có mặt đã chấm đủ','Đang làm','warn'),('Chấm BTVN buổi trước','Chưa bắt đầu','Chưa làm','')]
STEPS_DONE=[('Điểm danh','4/4 em đã điểm danh','Xong','ok'),('Nội dung buổi và BTVN','3 dòng nội dung · BTVN đã nhập','Xong','ok'),('Chấm nhận xét từng em','3/3 em có mặt đã chấm đủ','Xong','ok'),('Chấm BTVN buổi trước','3/3 em có mặt đã có trạng thái','Xong','ok')]
STEPS_KHONG=[('Điểm danh','4/4 em đã điểm danh','Xong','ok'),('Nội dung buổi và BTVN','3 dòng nội dung · Không giao BTVN','Xong','ok'),('Chấm nhận xét từng em','1/3 em có mặt đã chấm đủ','Đang làm','warn')]
STEPS_KHONG_DONE=[('Điểm danh','4/4 em đã điểm danh','Xong','ok'),('Nội dung buổi và BTVN','3 dòng nội dung · Không giao BTVN','Xong','ok'),('Chấm nhận xét từng em','3/3 em có mặt đã chấm đủ','Xong','ok')]
STEPS_BTVN=[('Điểm danh','4/4 em đã điểm danh','Xong','ok'),('Nội dung buổi và BTVN','3 dòng nội dung · thiếu BTVN giao mới','Đang làm','warn'),('Chấm nhận xét từng em','Chưa bắt đầu','Chưa làm',''),('Chấm BTVN buổi trước','Chưa bắt đầu','Chưa làm','')]
def skipcard(t,why):
    return '<button class="hmt-box cardrow" type="button" style="padding:12px;opacity:.7" data-toast="Bước 4 được bỏ qua: %s (R-GIO-06)."><span style="width:28px;height:28px;border-radius:14px;background:var(--bg-subtle);display:flex;align-items:center;justify-content:center;font-weight:600">4</span><span style="flex:1;min-width:0"><b style="font-size:15px;display:block">%s</b><span class="hmt-help" style="margin:2px 0 0">%s. Không đòi, không chặn dấu thời hạn</span></span>%s</button>'%(why,t,why,tag('Bỏ qua',''))
def progbox(done,total,deadline,stamp=None):
    pct=int(100*done/total)
    s='<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:8px"><div style="display:flex;justify-content:space-between;align-items:center"><b>Tiến độ</b><b class="hmt-num">%d/%d bước</b></div><div style="height:6px;background:var(--bg-subtle);border-radius:3px"><div style="width:%d%%;height:100%%;background:var(--brand-500);border-radius:3px"></div></div>'%(done,total,pct)
    if stamp: s+='<div style="display:flex;align-items:center;gap:8px">%s<span class="hmt-help" style="margin:0">%s</span></div>'%(stamp[0],stamp[1])
    else: s+='<div style="display:flex;align-items:center;gap:6px" class="hmt-help">%s%s</div>'%(ic(I['clock']),deadline)
    return s+'</div>'
BTN=lambda dis=False:'<div style="padding:10px 12px 12px;background:var(--bg-surface);border-top:1px solid var(--divider)"><button class="hmt-btn hmt-btn-primary hmt-btn-lg" type="button" data-open="gv09" style="width:100%;min-height:48px">Kiểm còn thiếu</button><span class="hmt-help" style="display:block;text-align:center;margin:6px 0 0">Dấu Đúng hạn hoặc Trễ hạn tự đóng khi đủ bốn bước</span></div>'
SUB='Đại số 9 · cơ bản A · Buổi 5 · 24/10 18:00–19:30'
SUB1='Đại số 9 · cơ bản A · Buổi 1 · 10/10 18:00–19:30'
def with_dlg(html,dlg): return html[:-6]+dlg+'</div>'
def gv04_dt(variant='doing',dlg=None):
    if variant=='doing': body=progbox(2,4,'Hạn hoàn tất 25/10 03:30 · còn 5 giờ')+''.join(stepcard(i+1,*s) for i,s in enumerate(STEPS_DOING)); foot=BTN()
    elif variant=='dung': body=progbox(4,4,'',(tag('Đúng hạn','ok'),'Dấu đóng tự động lúc 24/10 22:10 · hạn 25/10 03:30'))+''.join(stepcard(i+1,*s) for i,s in enumerate(STEPS_DONE)); foot='<div style="padding:12px;background:var(--bg-surface);border-top:1px solid var(--divider);display:flex;flex-direction:column;gap:8px"><span class="hmt-help" style="text-align:center;margin:0">Đủ bốn bước, dấu đã đóng tự động. Bài "Nộp sau" vẫn cập nhật được ở bước 4 (R-GV-11).</span><button class="hmt-btn" type="button" data-open="gv09" style="min-height:44px">Kiểm còn thiếu</button></div>'
    elif variant=='tre': body=progbox(4,4,'',(tag('Trễ hạn · 2,5 giờ','bad'),'Dấu đóng tự động lúc 25/10 06:00 · hạn 25/10 03:30'))+''.join(stepcard(i+1,*s) for i,s in enumerate(STEPS_DONE)); foot='<div style="padding:12px;background:var(--bg-surface);border-top:1px solid var(--divider);display:flex;flex-direction:column;gap:8px"><span class="hmt-help" style="text-align:center;margin:0">Đủ bốn bước, dấu Trễ hạn đã đóng tự động, không đổi được (R-GV-05).</span><button class="hmt-btn" type="button" data-open="gv09" style="min-height:44px">Kiểm còn thiếu</button></div>'
    elif variant in('khong_btvn','dau_lop','khong_btvn_xong'):
        # Buổi chỉ còn ba bước (R-GIO-06): buổi trước không giao BTVN, hoặc buổi đầu của lớp. Bước 4 bỏ qua, không đòi.
        dau=(variant=='dau_lop')
        why='Buổi đầu của lớp, chưa có buổi trước' if dau else 'Buổi trước không giao BTVN'
        sub=SUB1 if dau else SUB
        if variant=='khong_btvn':
            body=progbox(2,3,'Hạn hoàn tất 25/10 03:30 · còn 5 giờ')+''.join(stepcard(i+1,*s_) for i,s_ in enumerate(STEPS_KHONG))+skipcard('Chấm BTVN buổi trước',why)
            foot=BTN().replace('Dấu Đúng hạn hoặc Trễ hạn tự đóng khi đủ bốn bước','Dấu Đúng hạn hoặc Trễ hạn tự đóng khi đủ ba bước'); dlg=gv09d3(340,'khong')
        else:
            st=STEPS_KHONG_DONE if not dau else [x if i!=1 else (x[0],'3 dòng nội dung · BTVN đã nhập',x[2],x[3]) for i,x in enumerate(STEPS_KHONG_DONE)]
            stamp=(tag('Đúng hạn','ok'),'Dấu đóng tự động lúc 10/10 21:10 · hạn 11/10 03:30') if dau else (tag('Đúng hạn','ok'),'Dấu đóng tự động lúc 24/10 22:10 · hạn 25/10 03:30')
            body=progbox(3,3,'',stamp)+''.join(stepcard(i+1,*s_) for i,s_ in enumerate(st))+skipcard('Chấm BTVN buổi trước',why)
            foot='<div style="padding:12px;background:var(--bg-surface);border-top:1px solid var(--divider);display:flex;flex-direction:column;gap:8px"><span class="hmt-help" style="text-align:center;margin:0">Đủ ba bước, dấu đã đóng tự động. %s nên bước 4 bỏ qua (R-GIO-06).</span><button class="hmt-btn" type="button" data-open="gv09" style="min-height:44px">Kiểm còn thiếu</button></div>'%why
            dlg=gv09d3(340,'dau' if dau else 'khong',True)
        h=phone('kg','Buổi dạy',sub,body,back=True,foot=foot)
        ttl={'khong_btvn':'GV-04 · Buổi dạy · buổi trước không giao BTVN (điện thoại)','dau_lop':'GV-04 · Buổi dạy · buổi đầu của lớp (điện thoại)','khong_btvn_xong':'GV-04 · Buổi dạy · buổi trước không giao BTVN, đủ ba bước (điện thoại)'}[variant]
        return P('kg',ttl,390,844,with_dlg(h,dlg))
    elif variant=='thieu_btvn':
        body=progbox(1,4,'Hạn hoàn tất 25/10 03:30 · còn 5 giờ')+''.join(stepcard(i+1,*s_) for i,s_ in enumerate(STEPS_BTVN)); foot=BTN()
        h=phone('kg','Buổi dạy',SUB,body,back=True,foot=foot)
        return P('kg','GV-09 · Kiểm còn thiếu · chưa chọn BTVN giao mới (điện thoại)',390,844,with_dlg(h,gv09d_btvn(340)))
    elif variant=='chua_chot':
        body=('<div class="hmt-alert hmt-alert-info" role="alert">'+ic('<circle cx="12" cy="12" r="10" /><path d="M12 8v4" /><path d="M12 16h.01" />')+'<span><b>Buổi chưa chốt danh sách.</b> Chưa có dòng điểm danh nên chưa điểm danh, chưa chấm được. Giáo viên không tạo dòng điểm danh (R-GV-08, R-GIO-02). Danh sách sẽ được hệ thống chốt trước giờ học.</span></div>'
          +stepcard(1,'Điểm danh','Chờ chốt danh sách','Chờ','',True)+stepcard(2,'Nội dung buổi và BTVN','Nhập được trước','Chưa làm','')+stepcard(3,'Chấm nhận xét từng em','Chờ điểm danh','Chờ','',True)+stepcard(4,'Chấm BTVN buổi trước','Chờ điểm danh','Chờ','',True))
        foot='<div class="hmt-help" style="padding:12px;text-align:center;background:var(--bg-surface);border-top:1px solid var(--divider);margin:0">Dấu thời hạn chỉ tính khi buổi đã chốt danh sách và đủ bốn bước.</div>'
        h=phone('kg','Buổi dạy','Đại số 8 · cơ bản A · Buổi 1 · 25/10 17:00',body,back=True,foot=foot); return page('kg','GV-04 · Buổi dạy · chưa chốt danh sách (điện thoại)',390,844,h,EXTRA_PC)
    if dlg is None: dlg=gv09d(340,{'doing':'thieu','dung':'dung','tre':'tre'}[variant],False)
    h=phone('kg','Buổi dạy',SUB,body,back=True,foot=foot)
    return P('kg','GV-04 · Buổi dạy (điện thoại)',390,844,with_dlg(h,dlg))
def gv04_state(kind):
    if kind=='tai': body='<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:8px"><i class="sk" style="width:40%;height:14px"></i><i class="sk" style="width:100%;height:6px"></i><i class="sk" style="width:60%;height:12px"></i></div>'+sk(4); t='GV-04 · Buổi dạy · đang tải (điện thoại)'; sub=SUB
    else: body=empty(IC_L,'Bạn không xem được buổi này','Giáo viên và trợ giảng chỉ thấy buổi của lớp mình được phân công (R-GV-08, R-GV-09). Nếu đây là lớp của bạn, hãy liên hệ quản trị viên.','Về trang Hôm nay','Về trang Hôm nay (màn GV-02).'); t='GV-04 · Buổi dạy · không có quyền (điện thoại)'; sub=''
    return P('kg',t,390,844,phone('kg','Buổi dạy',sub,body,back=True))
def lstep(i,t,s,tag_,tone,act=False):
    return '<button type="button" class="cardrow" style="padding:12px 14px;border:0;border-bottom:1px solid var(--divider);background:%s" data-toast="Mở bước: %s."><span style="width:26px;height:26px;border-radius:13px;background:var(--bg-subtle);display:flex;align-items:center;justify-content:center;font-weight:600;font-size:13px">%d</span><span style="flex:1;min-width:0"><b style="font-size:14px;display:block">%s</b><span class="hmt-help" style="margin:2px 0 0">%s</span></span>%s</button>'%('var(--brand-50,#FDF1EA)' if act else 'transparent',t,i,t,s,tag(tag_,tone))
def pills5(cur): return '<div class="hmt-pills" role="group" aria-label="Điểm 1 đến 5">'+''.join('<button type="button" aria-pressed="%s" style="min-width:36px">%d</button>'%('true' if str(i)==cur else 'false',i) for i in range(1,6))+'</div>'
def gv04_pc(dlg='',ready=False,stamp=None,title='Đại số 9 · cơ bản A · Buổi 5 · 24/10 18:00–19:30',deadline='Hạn hoàn tất 25/10 03:30 · còn 5 giờ'):
    left=''.join(lstep(i+1,*s,act=(i==2)) for i,s in enumerate(STEPS_DONE if ready else STEPS_DOING))
    sample=''.join('<tr%s><td><b>%s</b><div class="hmt-help" style="margin:0">%s</div></td><td>%s</td><td class="hmt-help">%s</td></tr>'%(' style="opacity:.55"' if v else '',n,st,'<span class="hmt-help" style="margin:0">Vắng: không có điểm</span>' if v else pills5(c),s_) for n,st,c,s_,v in [('Trần Gia Hân','Có mặt','4','Đủ',False),('Đỗ Phương Thảo','Có mặt','3','Đủ' if ready else 'Chưa đủ',False),('Bùi Tuệ Minh','Vắng có phép','','Không chấm',True),('Vũ Hải Đăng','Có mặt','5' if ready else '','Đủ' if ready else 'Chưa chấm',False)])
    content=('<div style="display:flex;gap:16px;align-items:flex-start;height:100%"><section style="width:420px;display:flex;flex-direction:column;gap:12px">'+progbox(4 if ready else 2,4,deadline,stamp)+'<div class="hmt-box" style="padding:0;overflow:hidden">'+left+'</div><button class="hmt-btn '+('' if ready else 'hmt-btn-primary ')+'hmt-btn-lg" type="button" data-open="gv09">Kiểm còn thiếu</button><span class="hmt-help" style="margin:0;text-align:center">Dấu Đúng hạn hoặc Trễ hạn tự đóng khi đủ bốn bước</span></section>'
      '<section class="hmt-box" style="flex:1;min-width:0;padding:16px"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px"><b style="font-size:16px">Bước 3 · Chấm nhận xét từng em</b><button class="hmt-btn hmt-btn-primary" type="button" data-toast="Mở bước chấm nhận xét (màn GV-07).">Mở bước</button></div><div class="hmt-table-wrap"><table class="hmt-table"><thead><tr><th>Học sinh</th><th>Thái độ · Tập trung (1–5)</th><th>Trạng thái</th></tr></thead><tbody>'+sample+'</tbody></table></div><p class="hmt-help" style="margin:10px 0 0">Tóm tắt một tiêu chí. Em vắng không có điểm (R-GV-04). Ô trống là chưa chấm, khác điểm 0 (R-GV-02).</p></section></div>')
    h=pcshell('Hôm nay','Hôm nay › Buổi dạy',title,content,dlg=dlg)
    return P('kg','GV-04 · Buổi dạy (laptop, hai cột)',1440,900,h)
def skiprow(t,why):
    return '<div style="padding:12px 14px;border-bottom:1px solid var(--divider);display:flex;align-items:center;gap:10px;opacity:.7"><span style="width:26px;height:26px;border-radius:13px;background:var(--bg-subtle);display:flex;align-items:center;justify-content:center;font-weight:600;font-size:13px">4</span><span style="flex:1;min-width:0"><b style="font-size:14px;display:block">%s</b><span class="hmt-help" style="margin:2px 0 0">%s. Không đòi, không chặn dấu thời hạn</span></span>%s</div>'%(t,why,tag('Bỏ qua',''))
def gv04_pc3(variant):
    """Laptop hai cột cho buổi chỉ còn ba bước (R-GIO-06) và cho khung thiếu BTVN giao mới. Dựng từ khuôn danh sách bước laptop, chỉ đổi số bước và chữ."""
    if variant=='thieu_btvn':
        left=''.join(lstep(i+1,*s_,act=(i==1)) for i,s_ in enumerate(STEPS_BTVN))
        prog=progbox(1,4,'Hạn hoàn tất 25/10 03:30 · còn 5 giờ')
        right=('<section class="hmt-box" style="flex:1;min-width:0;padding:16px"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px"><b style="font-size:16px">Bước 2 · Nội dung buổi và BTVN</b><button class="hmt-btn hmt-btn-primary" type="button" data-toast="Mở bước nội dung buổi và BTVN (màn GV-06).">Mở bước</button></div>'
          '<ul style="margin:0;padding:0;list-style:none">'+''.join('<li style="padding:8px 0;border-bottom:1px solid var(--divider);font-size:14px">%s</li>'%l for l in ['Phương trình bậc nhất một ẩn','Giải bài toán bằng cách lập phương trình','Bất đẳng thức cơ bản'])+'<li style="padding:8px 0;font-size:14px"><b>BTVN giao mới:</b> <span style="color:var(--danger-600,#C62828)">chưa nhập. Nhập BTVN giao mới hoặc tích Buổi này không giao BTVN</span></li></ul>'
          '<p class="hmt-help" style="margin:10px 0 0">Chưa chọn thì bước 2 chưa tính Xong (R-GIO-06).</p></section>')
        dlg=gv09d_btvn(520);ttl='GV-09 · Kiểm còn thiếu · chưa chọn BTVN giao mới (laptop)';sub=SUB
        btn='<button class="hmt-btn hmt-btn-primary hmt-btn-lg" type="button" data-open="gv09">Kiểm còn thiếu</button><span class="hmt-help" style="margin:0;text-align:center">Dấu Đúng hạn hoặc Trễ hạn tự đóng khi đủ bốn bước</span>'
    else:
        dau=(variant=='dau_lop');xong=(variant in ('khong_btvn_xong','dau_lop'))
        why='Buổi đầu của lớp, chưa có buổi trước' if dau else 'Buổi trước không giao BTVN'
        st=STEPS_KHONG_DONE if xong else STEPS_KHONG
        if dau: st=[x if i!=1 else (x[0],'3 dòng nội dung · BTVN đã nhập',x[2],x[3]) for i,x in enumerate(st)]
        left=''.join(lstep(i+1,*s_,act=(i==2)) for i,s_ in enumerate(st))+skiprow('Chấm BTVN buổi trước',why)
        stamp=((tag('Đúng hạn','ok'),'Dấu đóng tự động lúc 10/10 21:10 · hạn 11/10 03:30') if dau else (tag('Đúng hạn','ok'),'Dấu đóng tự động lúc 24/10 22:10 · hạn 25/10 03:30')) if xong else None
        prog=progbox(3 if xong else 2,3,'Hạn hoàn tất 25/10 03:30 · còn 5 giờ',stamp)
        sample=''.join('<tr%s><td><b>%s</b><div class="hmt-help" style="margin:0">%s</div></td><td>%s</td><td class="hmt-help">%s</td></tr>'%(' style="opacity:.55"' if v else '',n,st_,'<span class="hmt-help" style="margin:0">Vắng: không có điểm</span>' if v else pills5(c),s_) for n,st_,c,s_,v in [('Trần Gia Hân','Có mặt','4','Đủ',False),('Đỗ Phương Thảo','Có mặt','3','Đủ' if xong else 'Chưa đủ',False),('Bùi Tuệ Minh','Vắng có phép','','Không chấm',True),('Vũ Hải Đăng','Có mặt','5' if xong else '','Đủ' if xong else 'Chưa chấm',False)])
        right=('<section class="hmt-box" style="flex:1;min-width:0;padding:16px"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px"><b style="font-size:16px">Bước 3 · Chấm nhận xét từng em</b><button class="hmt-btn hmt-btn-primary" type="button" data-toast="Mở bước chấm nhận xét (màn GV-07).">Mở bước</button></div><div class="hmt-table-wrap"><table class="hmt-table"><thead><tr><th>Học sinh</th><th>Thái độ · Tập trung (1–5)</th><th>Trạng thái</th></tr></thead><tbody>'+sample+'</tbody></table></div><p class="hmt-help" style="margin:10px 0 0">Tóm tắt một tiêu chí. Em vắng không có điểm (R-GV-04). %s nên không có bước chấm BTVN: không đòi, không chặn dấu thời hạn (R-GIO-06).</p></section>'%why)
        dlg=gv09d3(520,'dau' if dau else 'khong',xong);sub=SUB1 if dau else SUB
        ttl={'khong_btvn':'GV-04 · Buổi dạy · buổi trước không giao BTVN (laptop)','khong_btvn_xong':'GV-04 · Buổi dạy · buổi trước không giao BTVN, đủ ba bước (laptop)','dau_lop':'GV-04 · Buổi dạy · buổi đầu của lớp (laptop)'}[variant]
        btn=('<button class="hmt-btn %shmt-btn-lg" type="button" data-open="gv09">Kiểm còn thiếu</button><span class="hmt-help" style="margin:0;text-align:center">Dấu Đúng hạn hoặc Trễ hạn tự đóng khi đủ ba bước</span>'%('' if xong else 'hmt-btn-primary '))
    content=('<div style="display:flex;gap:16px;align-items:flex-start;height:100%"><section style="width:420px;display:flex;flex-direction:column;gap:12px">'+prog+'<div class="hmt-box" style="padding:0;overflow:hidden">'+left+'</div>'+btn+'</section>'+right+'</div>')
    h=pcshell('Hôm nay','Hôm nay › Buổi dạy',sub,content,dlg=dlg)
    return P('kg',ttl,1440,900,h)
# ---------- GV-02
def sess(t,e,n,sub,tag_,tone,toast='Mở buổi (màn GV-04).'):
    return '<div style="display:flex;gap:10px"><div style="width:44px;text-align:right;font-size:12px;color:var(--text-secondary);padding-top:12px">%s<br>%s</div><button class="hmt-box cardrow" type="button" style="padding:10px 12px;border-left:4px solid var(--brand-500)" data-toast="%s"><span style="flex:1"><b style="font-size:14px;display:block">%s</b><span class="hmt-help" style="margin:2px 0 0">%s</span></span>%s</button></div>'%(t,e,toast,n,sub,tag(tag_,tone))
def todo(n,sub,tag_,tone): return '<button class="hmt-box cardrow" type="button" style="padding:12px" data-toast="Mở buổi (màn GV-04)."><span style="flex:1"><b style="font-size:14px;display:block">%s</b><span class="hmt-help" style="margin:2px 0 0">%s</span></span>%s%s</button>'%(n,sub,tag(tag_,tone),ic(I['next']))
H2=lambda t:'<b style="font-size:13px;color:var(--text-secondary);margin-top:4px">%s</b>'%t
TODO=[('Hình 9 · cơ bản A · Buổi 5','Kết thúc 22/10 15:30 · hạn 22/10 23:30','Quá hạn 47 giờ','bad'),('Hình 9 · cơ bản A · Buổi 6','Kết thúc 15:30 · hạn 23:30','Còn 1 giờ','bad'),('Đại số 9 · cơ bản A · Buổi 5','Kết thúc 19:30 · hạn 25/10 03:30','Còn 5 giờ','warn')]
SESS=[('08:00','09:30','Toán 6 · cơ bản B · Buổi 9','P201 · Học chính','Đã hoàn tất · Đúng hạn','ok'),('14:00','15:30','Hình 9 · cơ bản A · Buổi 6','P305 · Bổ trợ','Cần hoàn tất','warn'),('18:00','19:30','Đại số 9 · cơ bản A · Buổi 5','P201 · Học chính','Cần hoàn tất','warn')]
def gv02_dt():
    body=H2('VIỆC SẮP TRỄ HẠN / QUÁ HẠN')+''.join(todo(*t) for t in TODO)+H2('BUỔI HÔM NAY · 3 BUỔI')+''.join(sess(*s) for s in SESS)
    return P('kg','GV-02 · Hôm nay (điện thoại)',390,844,phone('kg','Hôm nay','Thứ Bảy 24/10',body,active='Hôm nay'))
def gv02_pc():
    left='<section style="flex:1;min-width:0;display:flex;flex-direction:column;gap:10px"><b style="font-size:13px;color:var(--text-secondary)">BUỔI HÔM NAY · 3 BUỔI</b>'+''.join(sess(*s) for s in SESS)+'</section>'
    right='<section style="width:440px;display:flex;flex-direction:column;gap:10px"><b style="font-size:13px;color:var(--text-secondary)">VIỆC SẮP TRỄ HẠN / QUÁ HẠN</b>'+''.join(todo(*t) for t in TODO)+'<div class="hmt-box" style="padding:12px 14px"><b>Tuần này</b><div class="hmt-help" style="margin:4px 0 0">7 buổi dạy · 4 đã hoàn tất · 0 trễ hạn</div></div></section>'
    return P('kg','GV-02 · Hôm nay (laptop)',1440,900,pcshell('Hôm nay','Hôm nay','Thứ Bảy 24/10',  '<div style="display:flex;gap:24px;align-items:flex-start">'+left+right+'</div>'))
def gv02_state(kind):
    if kind=='trong': body=empty(IC_C,'Hôm nay bạn không có buổi dạy','Không có việc sắp trễ hạn hay quá hạn. Buổi tiếp theo: Thứ Hai 26/10 19:30.','Xem lịch dạy','Chuyển sang: Lịch dạy'); t='trống'
    elif kind=='tai': body=sk(2)+sk(3); t='đang tải'
    else: body=empty(IC_L,'Tài khoản chưa liên kết hồ sơ giáo viên','Bạn chỉ thấy buổi dạy của mình (R-GV-08). Hãy liên hệ quản trị viên để liên kết tài khoản với hồ sơ giáo viên.','Liên hệ quản trị viên','Đã mở hướng dẫn liên hệ quản trị viên.'); t='không có quyền'
    return P('kg','GV-02 · Hôm nay · %s (điện thoại)'%t,390,844,phone('kg','Hôm nay','Thứ Bảy 24/10' if kind!='quyen' else '',body,active='Hôm nay'))
# ---------- GV-03
WEEK=[('T2','19',[('19:30','21:00','Toán 7 · nâng cao · Buổi 12','P202',0)]),('T3','20',[]),('T4','21',[('18:00','19:30','Đại số 9 · cơ bản A · Buổi 4','P201',0)]),('T5','22',[('14:00','15:30','Hình 9 · cơ bản A · Buổi 5','P305',0)]),('T6','23',[]),('T7','24',[('08:00','09:30','Toán 6 · cơ bản B · Buổi 9','P201',0),('14:00','15:30','Hình 9 · cơ bản A · Buổi 6','P305',1),('18:00','19:30','Đại số 9 · cơ bản A · Buổi 5','P201',0)]),('CN','25',[('19:30','21:00','Toán 7 · nâng cao · Buổi 13','P202',0)])]
def gv03_dt():
    strip='<div class="dstrip" role="group" aria-label="Chọn ngày" style="display:flex;gap:4px;justify-content:space-between">'+''.join('<button type="button" class="hmt-btn" data-day="%s" aria-pressed="%s" style="flex:1;min-width:44px;min-height:56px;flex-direction:column;padding:4px"><span style="font-size:11px">%s</span><b>%s</b></button>'%(d,'true' if d=='24' else 'false',w,d) for w,d,_ in WEEK)+'</div>'
    panels=''
    for w,d,ss in WEEK:
        inner=''.join(sess(a,b,n,'Phòng %s · CS1 · %s'%(r,'Bổ trợ' if bt else 'Học chính'),'Bổ trợ' if bt else 'Học chính','') for a,b,n,r,bt in ss) or '<div class="hmt-box hmt-empty" style="padding:24px 12px;text-align:center"><b style="font-size:14px">Ngày này không có buổi dạy</b></div>'
        panels+='<div data-panel="%s" style="%sdisplay:%s;flex-direction:column;gap:10px"><div style="display:flex;justify-content:space-between;margin-top:8px"><b>%s %s/10</b><span class="hmt-help" style="margin:0">%d buổi</span></div>%s</div>'%(d,'', 'flex' if d=='24' else 'none',w,d,len(ss),inner)
    panels=panels.replace('display:flex','display:flex')
    return P('kg','GV-03 · Lịch dạy (điện thoại, theo ngày)',390,844,phone('kg','Lịch dạy','Chỉ buổi của tôi · tuần 19–25/10',strip+panels,active='Lịch dạy'))
def gv03_pc():
    H0=7; PX=40
    top=lambda t:(int(t[:2])-H0)*PX+int(t[3:])*PX//60
    hours=''.join('<div style="height:%dpx;font-size:11px;color:var(--text-secondary);text-align:right;padding-right:6px;box-sizing:border-box;border-top:1px solid var(--divider)">%02d:00</div>'%(PX,h) for h in range(H0,22))
    cols=''
    for w,d,ss in WEEK:
        blocks=''.join('<button type="button" class="blk" style="top:%dpx;height:%dpx%s" data-toast="Mở buổi (màn GV-04)."><b>%s–%s</b><br>%s<br><span style="color:var(--text-secondary)">%s%s</span></button>'%(top(a),top(b)-top(a)-2,';border-left-color:var(--info-600,#1565C0)' if bt else '',a,b,n,r,' · Bổ trợ' if bt else '') for a,b,n,r,bt in ss)
        cols+='<div class="wk" style="flex:1;min-width:0;height:%dpx;%s">%s</div>'%(15*PX,'background:var(--brand-50,#FDF1EA)' if d=='24' else '',blocks)
    heads=''.join('<div style="flex:1;text-align:center;padding:8px 0;border-left:1px solid var(--divider)%s"><span class="hmt-help" style="margin:0">%s</span><br><b>%s/10</b></div>'%(';background:var(--brand-50,#FDF1EA)' if d=='24' else '',w,d) for w,d,_ in WEEK)
    week='<div data-vpanel="tuan" class="hmt-box" style="padding:0;overflow:hidden"><div style="display:flex"><div style="width:52px"></div>'+heads+'</div><div><div style="display:flex"><div style="width:52px;flex:none">'+hours+'</div>'+cols+'</div></div></div>'
    # tháng
    cnt={0:1,2:1,3:1,5:3,6:1}
    cells=''
    for k in range(35):
        dnum=k-2  # 1/10 = thứ Năm (index 3) → ô đầu là 28/9
        label=dnum if 1<=dnum<=31 else (30+dnum if dnum<=0 else dnum-31)
        wd=k%7; inmonth=1<=dnum<=31
        c=cnt.get(wd,0) if inmonth else 0
        cells+='<div class="mday" style="%s"><b>%s</b>%s</div>'%('' if inmonth else 'opacity:.45',label,('<div style="margin-top:6px">%s</div>'%tag('%d buổi'%c,'')) if c else '')
    month='<div data-vpanel="thang" style="display:none"><div class="hmt-box" style="padding:0;overflow:hidden"><div style="display:grid;grid-template-columns:repeat(7,1fr);text-align:center;font-size:12px;padding:8px 0;background:var(--bg-subtle)">'+''.join('<b>%s</b>'%w for w in ['T2','T3','T4','T5','T6','T7','CN'])+'</div><div style="display:grid;grid-template-columns:repeat(7,1fr)">'+cells+'</div></div></div>'
    seg='<div class="hmt-pills" role="group" aria-label="Chế độ xem"><button type="button" data-vw="tuan" aria-pressed="true">Tuần</button><button type="button" data-vw="thang" aria-pressed="false">Tháng</button></div>'
    nav='<div style="display:flex;gap:8px;align-items:center;margin-bottom:12px"><button class="hmt-btn" type="button" data-toast="Tuần trước: 12–18/10.">Trước</button><button class="hmt-btn" type="button" data-toast="Về tuần này.">Tuần này</button><button class="hmt-btn" type="button" data-toast="Tuần sau: 26/10–1/11.">Sau</button><b style="margin-left:8px">19–25/10/2026</b><span style="flex:1"></span><span class="hmt-help" style="margin:0">Chỉ buổi của tôi (R-GV-08)</span>'+seg+'</div>'
    return P('kg','GV-03 · Lịch dạy (laptop, cả tuần)',1440,900,pcshell('Lịch dạy','Lịch dạy','Lịch dạy của tôi',nav+week+month))
def gv03_state(kind):
    if kind=='trong': body=empty(IC_C,'Tuần này bạn chưa có buổi dạy','Chỉ hiện buổi của lớp bạn được phân công (R-GV-08).','Về tuần này','Về tuần này.'); t='trống'
    elif kind=='tai': body='<div style="display:flex;gap:4px">'+''.join('<i class="sk" style="flex:1;height:56px"></i>' for _ in range(7))+'</div>'+sk(3); t='đang tải'
    else: body=empty(IC_L,'Bạn không xem được lịch này','Giáo viên chỉ thấy lịch của mình. Hãy liên hệ quản trị viên nếu tài khoản chưa liên kết hồ sơ giáo viên (R-GV-08).','Về trang Hôm nay','Về trang Hôm nay (màn GV-02).'); t='không có quyền'
    return P('kg','GV-03 · Lịch dạy · %s (điện thoại)'%t,390,844,phone('kg','Lịch dạy','' if kind=='quyen' else 'Chỉ buổi của tôi',body,active='Lịch dạy'))
# ---------- GV-01
def gv01_dt():
    body='<div class="slot" style="flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px"><b>Vùng nội dung của tab đang chọn</b><span>GV-02 Hôm nay · GV-03 Lịch dạy · GV-10 Lớp · GV-12 Cần làm</span></div>'
    return P('kg','GV-01 · Khung cổng giáo viên (điện thoại)',390,844,phone('kg','Hôm nay','Cô Mai · Giáo viên · CS1',body,active='Hôm nay'))
def gv01_pc():
    content='<div class="slot" style="height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px"><b>Vùng nội dung của tab đang chọn</b><span>Menu trái thu gọn, bấm nút ba gạch để mở rộng. GV-02, 03, 10, 12 hiện ở đây.</span></div>'
    return P('kg','GV-01 · Khung cổng giáo viên (laptop)',1440,900,pcshell('Hôm nay','Cổng giáo viên','Hôm nay',content))
def gv01_quyen():
    body=empty(IC_L,'Tài khoản chưa liên kết hồ sơ giáo viên','Cổng giáo viên chỉ mở cho giáo viên và trợ giảng được phân công (R-GV-08, R-GV-13). Hãy liên hệ quản trị viên.','Liên hệ quản trị viên','Đã mở hướng dẫn liên hệ quản trị viên.')
    return P('kg','GV-01 · Khung cổng · không có quyền (điện thoại)',390,844,phone('kg','Cổng giáo viên','',body))
# ---------- khung
D_THIEU_P=gv09d(340,'thieu'); D_DU_P=gv09d(340,'dung'); D_THIEU_C=gv09d(520,'thieu'); D_DU_C=gv09d(520,'tre_hinh')
def build():
    F={}
    F['GV01_dt']=gv01_dt();F['GV01_pc']=gv01_pc();F['GV01_quyen']=gv01_quyen()
    F['GV02_dt']=gv02_dt();F['GV02_pc']=gv02_pc();F['GV02_trong']=gv02_state('trong');F['GV02_tai']=gv02_state('tai');F['GV02_quyen']=gv02_state('quyen')
    F['GV03_dt']=gv03_dt();F['GV03_pc']=gv03_pc();F['GV03_trong']=gv03_state('trong');F['GV03_tai']=gv03_state('tai');F['GV03_quyen']=gv03_state('quyen')
    F['GV04_dt']=gv04_dt('doing') ; F['GV04_pc']=gv04_pc(D_THIEU_C.replace('display:flex','display:none',1)) ; F['GV04_dung_han']=gv04_dt('dung');F['GV04_tre_han']=gv04_dt('tre');F['GV04_chua_chot']=gv04_dt('chua_chot');F['GV04_tai']=gv04_state('tai');F['GV04_quyen']=gv04_state('quyen')
    F['GV04_khong_btvn']=gv04_dt('khong_btvn');F['GV04_khong_btvn_xong']=gv04_dt('khong_btvn_xong');F['GV04_dau_lop']=gv04_dt('dau_lop');F['GV09_thieu_btvn_dt']=gv04_dt('thieu_btvn')
    F['GV04_khong_btvn_pc']=gv04_pc3('khong_btvn');F['GV04_khong_btvn_xong_pc']=gv04_pc3('khong_btvn_xong');F['GV04_dau_lop_pc']=gv04_pc3('dau_lop');F['GV09_thieu_btvn_pc']=gv04_pc3('thieu_btvn')
    F['GV09_thieu_dt']=gv04_dt('doing',D_THIEU_P);F['GV09_du_dt']=gv04_dt('dung',D_DU_P);F['GV09_thieu_pc']=gv04_pc(D_THIEU_C);F['GV09_du_pc']=gv04_pc(D_DU_C,True,(tag('Trễ hạn · 2,5 giờ','bad'),'Dấu đóng tự động lúc 25/10 02:00 · hạn 24/10 23:30'),'Hình 9 · cơ bản A · Buổi 6 · 24/10 14:00–15:30')
    for k in list(F):
        if k.startswith('GV09_'):
            F[k]=F[k].replace('<title>GV-04 · Buổi dạy (điện thoại)</title>','<title>GV-09 · Kiểm còn thiếu (điện thoại)</title>').replace('<title>GV-04 · Buổi dạy (laptop, hai cột)</title>','<title>GV-09 · Kiểm còn thiếu (laptop)</title>')
    return F
if __name__=='__main__':
    for k,v in build().items(): open(K.OUT+k+'.dc.html','w',encoding='utf-8').write(v)
    print('ok')
