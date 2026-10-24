# -*- coding: utf-8 -*-
# Bộ khuôn cổng Giáo viên (canvas thứ hai). Dựng từ khuôn K12 (đầu trang, script) và gói HMT.
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
mb=open('nv/project/K12.dc.html',encoding='utf-8').read()
HEAD=mb[:mb.find('<div class="k12"')]
SCR=mb[mb.find('<script type="text/x-dc"'):mb.find('class Component')]
OUT='c2/project/'
os.makedirs(OUT,exist_ok=True)
def ic(p,cls='hmt-ic'): return '<svg class="%s" viewBox="0 0 24 24" aria-hidden="true">%s</svg>'%(cls,p)
I={'home':'<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 22V12h6v10"/>',
'cal':'<rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
'users':'<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
'todo':'<path d="m3 17 2 2 4-4"/><path d="m3 7 2 2 4-4"/><path d="M13 6h8M13 12h8M13 18h8"/>',
'user':'<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
'next':'<path d="m9 18 6-6-6-6"/>','back':'<path d="m15 18-6-6 6-6"/>','ok':'<path d="M20 6 9 17l-5-5"/>','clock':'<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>'}
CSS=('.ix-toast{position:absolute;left:50%;bottom:84px;transform:translateX(-50%);background:var(--neutral-900,#211C16);color:#fff;padding:10px 14px;border-radius:8px;font-size:13px;opacity:0;pointer-events:none;transition:opacity .15s;z-index:60;max-width:340px;text-align:center}.ix-toast.on{opacity:1}'
 '.tabbar{display:flex;border-top:1px solid var(--divider);background:var(--bg-surface)}.tabbar button{flex:1;min-height:56px;border:0;background:transparent;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;font:inherit;font-size:11px;color:var(--text-secondary);cursor:pointer}.tabbar button[aria-current=page]{color:var(--brand-600,#C4531A);font-weight:600}'
 '.slot{border:1px dashed var(--border-strong,#B8AFA3);border-radius:8px;color:var(--text-secondary);font-size:13px;text-align:center;padding:24px 12px;background:var(--bg-subtle)}'
 '.cardrow{display:flex;align-items:center;gap:10px;width:100%;min-height:64px;text-align:left;font:inherit;color:inherit;cursor:pointer}'
 '.k14 input.c{width:44px;height:36px;text-align:center;font:inherit;font-size:15px;border:1px solid var(--border-default,#D9D2C7);border-radius:6px;background:var(--bg-surface)}.k14 input.c:focus{outline:2px solid var(--brand-500);outline-offset:0}'
 '.k14 tr.cur td{background:var(--brand-50,#FDF1EA)}')
def js(root,extra=''):
    return '''
  componentDidMount() {
    const root = document.querySelector('.%s'); if (!root) return;
    const toast = m => { let t = root.querySelector('.ix-toast'); if (!t) { t = document.createElement('div'); t.className = 'ix-toast'; root.appendChild(t); } t.textContent = m; t.classList.add('on'); clearTimeout(t._t); t._t = setTimeout(() => t.classList.remove('on'), 2600); };
    root.addEventListener('click', ev => {
      const tab = ev.target.closest('.tabbar button');
      if (tab) { tab.parentElement.querySelectorAll('button').forEach(b => b.removeAttribute('aria-current')); tab.setAttribute('aria-current', 'page'); toast('Chuyển sang: ' + tab.textContent.trim()); return; }
      const op = ev.target.closest('[data-open]'); if (op) { const d = root.querySelector('[data-dlg="' + op.getAttribute('data-open') + '"]'); if (d) d.style.display = 'flex'; return; }
      const cl = ev.target.closest('[data-close]'); if (cl) { const d = cl.closest('[data-dlg]'); if (d) d.style.display = 'none'; return; }
      const tb = ev.target.closest('[data-toast]'); if (tb) { toast(tb.getAttribute('data-toast')); return; }
      const b = ev.target.closest('[data-save]');
      if (b && !b.disabled) { const old = b.textContent; b.disabled = true; b.setAttribute('aria-disabled', 'true'); b.textContent = 'Đang lưu…';
        setTimeout(() => { b.disabled = false; b.setAttribute('aria-disabled', 'false'); b.textContent = old; toast(b.getAttribute('data-ok')); }, 900); }
    });%s
  }
'''%(root,extra)
def page(root,title,w,h,inner,extra=''):
    s=HEAD.replace('<title>K12 · Tác vụ từng bước (điện thoại)</title>','<title>%s</title>'%title).replace('</style>',CSS+'</style>',1)
    s+=inner+'\n</x-dc>\n'
    scr=SCR.replace('"width":390,"height":844','"width":%d,"height":%d'%(w,h))
    return s+scr+'class Component extends DCLogic {\n  renderVals() { return { yes: true }; }'+js(root,extra)+'\n}\n</script>\n</body>\n</html>\n'
TABS=[('Hôm nay','home'),('Lịch dạy','cal'),('Lớp','users'),('Cần làm','todo'),('Tài khoản','user')]
def tabbar(active):
    return '<nav class="tabbar" aria-label="Điều hướng chính">'+''.join('<button type="button"%s>%s<span>%s</span></button>'%(' aria-current="page"' if n==active else '',ic(I[i]),n) for n,i in TABS)+'</nav>'
def phone(root,title_top,sub,body,active=None,back=False,foot=''):
    top=('<div style="display:flex;align-items:center;gap:8px;padding:10px 12px;background:var(--bg-surface);border-bottom:1px solid var(--divider);min-height:56px">'
      +('<button class="hmt-iconbtn" type="button" aria-label="Quay lại" data-toast="Quay lại màn trước.">%s</button>'%ic(I['back']) if back else '')
      +'<div style="flex:1;min-width:0"><b style="font-size:17px;display:block">%s</b>%s</div></div>'%(title_top,('<span class="hmt-help" style="margin:0">%s</span>'%sub) if sub else ''))
    return ('<div class="%s" style="width:390px;height:844px;display:flex;flex-direction:column;background:var(--bg-page);overflow:hidden;position:relative">'%root
      +top+'<div style="flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:10px">%s</div>%s%s</div>'%(body,foot,tabbar(active) if active else ''))
FRAMES={}
# ---- K02
FRAMES['KG_K02']=('KG · K02 Khung điện thoại có thanh tab dưới',390,844,page('kg',  'KG · K02 Khung điện thoại có thanh tab dưới',390,844,
  phone('kg','Hôm nay','Tiêu đề trang ở trên. Nội dung đổi theo tab.','<div class="slot" style="flex:1;display:flex;align-items:center;justify-content:center">Vùng nội dung của màn<br>(cuộn dọc)</div>',active='Hôm nay')))
# ---- danh sách thẻ
def card(t,s,tag,tone=''):
    return '<button class="hmt-box cardrow" type="button" style="padding:12px" data-toast="Mở bản ghi."><span style="flex:1;min-width:0"><b style="font-size:15px;display:block">%s</b><span class="hmt-help" style="margin:2px 0 0">%s</span></span><span class="hmt-tag %s">%s</span>%s</button>'%(t,s,tone,tag,ic(I['next']))
cards=''.join([card('Đại số 9 · cơ bản A','12 học sinh · buổi tiếp theo 24/10 18:00','Đang học'),card('Hình 9 · cơ bản A','12 học sinh · buổi tiếp theo 25/10 18:00','Đang học'),card('Toán 6 · cơ bản B','9 học sinh · buổi tiếp theo 26/10 08:00','Đang học'),card('Toán 7 · nâng cao','8 học sinh · buổi tiếp theo 27/10 19:30','Đang học')])
FRAMES['KG_danh_sach_the']=('KG · Danh sách thẻ (điện thoại)',390,844,page('kg','KG · Danh sách thẻ (điện thoại)',390,844,
  phone('kg','Lớp của tôi','4 lớp được phân công',cards+'<span class="hmt-help" style="text-align:center;margin:4px 0">Hết danh sách</span>',active='Lớp')))
# ---- lịch ngày
days=[('T2','19',0),('T3','20',0),('T4','21',0),('T5','22',0),('T6','23',0),('T7','24',1),('CN','25',0)]
strip='<div role="group" aria-label="Chọn ngày" style="display:flex;gap:4px;justify-content:space-between">'+''.join('<button type="button" class="hmt-btn" data-toast="Xem ngày %s/10." style="flex:1;min-width:44px;min-height:56px;flex-direction:column;padding:4px;%s"><span style="font-size:11px">%s</span><b>%s</b></button>'%(n,'background:var(--brand-500);color:#fff;border-color:var(--brand-500)' if sel else '',d,n) for d,n,sel in days)+'</div>'
def slot(t,e,n,sub,tag):
    return '<div style="display:flex;gap:10px"><div style="width:44px;text-align:right;font-size:12px;color:var(--text-secondary);padding-top:10px">%s<br>%s</div><button class="hmt-box cardrow" type="button" style="padding:10px 12px;border-left:4px solid var(--brand-500)" data-toast="Mở buổi (màn GV-04)."><span style="flex:1"><b style="font-size:14px;display:block">%s</b><span class="hmt-help" style="margin:2px 0 0">%s</span></span><span class="hmt-tag">%s</span></button></div>'%(t,e,n,sub,tag)
ld=strip+'<div style="display:flex;justify-content:space-between;align-items:center"><b>Thứ Bảy, 24/10</b><span class="hmt-help" style="margin:0">3 buổi</span></div>'+slot('08:00','09:30','Toán 6 · cơ bản B','Phòng P201 · CS1','Học chính')+slot('14:00','15:30','Hình 9 · cơ bản A','Phòng P305 · CS1','Bổ trợ')+slot('18:00','19:30','Đại số 9 · cơ bản A','Phòng P201 · CS1','Học chính')
FRAMES['KG_lich_ngay']=('KG · Lịch ngày (điện thoại)',390,844,page('kg','KG · Lịch ngày (điện thoại)',390,844,phone('kg','Lịch dạy','Chỉ buổi của tôi',ld,active='Lịch dạy')))
# ---- bản ghi điện thoại
def kv(k,v): return '<div style="display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-bottom:1px solid var(--divider)"><span class="hmt-help" style="margin:0">%s</span><b style="font-size:14px;text-align:right">%s</b></div>'%(k,v)
rec=('<div class="hmt-box" style="padding:12px 14px"><div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><b style="font-size:16px">Đại số 9 · cơ bản A</b><span class="hmt-tag">Đang học</span></div>'
 +kv('Giáo viên','Cô Mai')+kv('Cơ sở','CS1 Nguyễn Chí Thanh')+kv('Sĩ số','12 học sinh')+kv('Buổi tiếp theo','24/10 · 18:00')+'</div>'
 +'<div class="hmt-box" style="padding:0"><b style="display:block;padding:12px 14px 6px">Học sinh</b>'+''.join('<button class="cardrow" type="button" style="padding:10px 14px;border:0;background:transparent;border-top:1px solid var(--divider)" data-toast="Mở học sinh (màn GV-13)."><span style="flex:1">%s</span>%s</button>'%(n,ic(I['next'])) for n in ['Trần Gia Hân','Đỗ Phương Thảo','Bùi Tuệ Minh'])+'</div>')
foot='<div style="padding:10px 12px;background:var(--bg-surface);border-top:1px solid var(--divider);display:flex;gap:8px"><button class="hmt-btn" type="button" data-toast="Yêu cầu bổ trợ (màn BUOI-09)." style="flex:1;min-height:48px">Yêu cầu bổ trợ</button><button class="hmt-btn hmt-btn-primary" type="button" data-toast="Tạo ticket (màn GV-14)." style="flex:1;min-height:48px">Tạo ticket</button></div>'
FRAMES['KG_ban_ghi_dt']=('KG · Bản ghi (điện thoại)',390,844,page('kg','KG · Bản ghi (điện thoại)',390,844,phone('kg','Lớp','Đại số 9 · cơ bản A',rec,back=True,foot=foot)))
def gv09(w):
    return ('<div class="hmt-scrim" data-dlg="gv09" style="position:absolute;inset:0;z-index:50;align-items:center;justify-content:center;padding:0;display:none"><div class="hmt-dialog" role="dialog" aria-label="Kiểm còn thiếu" style="width:%dpx;flex:0 0 %dpx;max-width:calc(100%% - 24px)">'
     '<div class="hmt-dialog-h"><h2>Kiểm còn thiếu</h2><button class="hmt-iconbtn x" type="button" aria-label="Đóng" data-close="1">%s</button></div>'
     '<div class="hmt-dialog-b"><div class="hmt-alert hmt-alert-warning" role="alert">%s<span><b>Chưa đủ bốn bước.</b> Còn thiếu các mục dưới đây (R-GV-04, R-GIO-06).</span></div>'
     '<ul style="margin:12px 0 0;padding-left:18px;font-size:13.5px;line-height:1.7"><li><b>Chưa chấm nhận xét:</b> Đỗ Phương Thảo, Vũ Hải Đăng</li><li><b>Chưa chấm BTVN buổi trước:</b> 3 em có mặt</li></ul>'
     '<p class="hmt-help" style="margin:12px 0 0">Khi lưu xong mục cuối cùng, hệ thống tự đóng dấu Đúng hạn hoặc Trễ hạn. Hạn: 25/10 03:30 (8 giờ sau khi buổi kết thúc, R-GV-05).</p></div>'
     '<div class="hmt-dialog-f"><button class="hmt-btn hmt-btn-primary" type="button" data-close="1">Quay lại các bước</button></div></div></div>')%(w,w,ic('<path d="M18 6 6 18"/><path d="m6 6 12 12"/>'),ic('<path d="M12 9v4"/><path d="M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>'))
# ---- danh sách bước GV-04 (điện thoại)
STEPS=[('Điểm danh','4/4 em đã điểm danh','Xong','hmt-tag-success'),('Nội dung buổi và BTVN','Đã nhập 3 dòng nội dung','Xong','hmt-tag-success'),('Chấm nhận xét từng em','1/3 em có mặt đã chấm đủ','Đang làm','hmt-tag-warning'),('Chấm BTVN buổi trước','Chưa bắt đầu','Chưa làm','')]
def step(i,t,s,tag,tone):
    return '<button class="hmt-box cardrow" type="button" style="padding:12px" data-toast="Mở bước: %s."><span style="width:28px;height:28px;border-radius:14px;background:var(--bg-subtle);display:flex;align-items:center;justify-content:center;font-weight:600">%d</span><span style="flex:1;min-width:0"><b style="font-size:15px;display:block">%s</b><span class="hmt-help" style="margin:2px 0 0">%s</span></span><span class="hmt-tag %s">%s</span>%s</button>'%(t,i,t,s,tone,tag,ic(I['next']))
stp=''.join(step(i+1,*s) for i,s in enumerate(STEPS))
prog=('<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:8px"><div style="display:flex;justify-content:space-between"><b>Tiến độ</b><b class="hmt-num">2/4 bước</b></div><div style="height:6px;background:var(--bg-subtle);border-radius:3px"><div style="width:50%;height:100%;background:var(--brand-500);border-radius:3px"></div></div><div style="display:flex;align-items:center;gap:6px" class="hmt-help">'+ic(I['clock'])+'Hạn hoàn tất 25/10 03:30 · còn 5 giờ</div></div>')
foot='<div style="padding:10px 12px 12px;background:var(--bg-surface);border-top:1px solid var(--divider)"><button class="hmt-btn hmt-btn-primary hmt-btn-lg" type="button" data-open="gv09" style="width:100%;min-height:48px">Kiểm còn thiếu</button><span class="hmt-help" style="display:block;text-align:center;margin:6px 0 0">Dấu Đúng hạn hoặc Trễ hạn tự đóng khi đủ bốn bước</span></div>'
FRAMES['KG_danh_sach_buoc']=('KG · Danh sách bước (điện thoại)',390,844,page('kg','KG · Danh sách bước (điện thoại)',390,844,phone('kg','Buổi dạy','Đại số 9 · cơ bản A · Buổi 5 · 24/10 18:00–19:30',prog+stp,back=True,foot=foot).replace('</nav></div>','</nav>'+gv09(340)+'</div>') if False else phone('kg','Buổi dạy','Đại số 9 · cơ bản A · Buổi 5 · 24/10 18:00–19:30',prog+stp,back=True,foot=foot)[:-6]+gv09(340)+'</div>'))
# ---- danh sách bước laptop
def lstep(i,t,s,tag,tone,act=False):
    return '<button type="button" class="cardrow" style="padding:12px 14px;border:0;border-bottom:1px solid var(--divider);background:%s" data-toast="Mở bước: %s."><span style="width:26px;height:26px;border-radius:13px;background:var(--bg-subtle);display:flex;align-items:center;justify-content:center;font-weight:600;font-size:13px">%d</span><span style="flex:1;min-width:0"><b style="font-size:14px;display:block">%s</b><span class="hmt-help" style="margin:2px 0 0">%s</span></span><span class="hmt-tag %s">%s</span></button>'%('var(--brand-50,#FDF1EA)' if act else 'transparent',t,i,t,s,tone,tag)
left=''.join(lstep(i+1,*s,act=(i==2)) for i,s in enumerate(STEPS))
def _pl(cur): return '<div class="hmt-pills" role="group" aria-label="Thái độ, thang 1 đến 5">'+''.join('<button type="button" aria-pressed="%s" style="min-width:36px">%d</button>'%('true' if str(i)==cur else 'false',i) for i in range(1,6))+'</div>'
rows=''.join('<tr%s><td><b>%s</b></td><td>%s</td><td class="hmt-help">%s</td></tr>'%(' style="opacity:.55"' if v else '',n,'<span class="hmt-help" style="margin:0">Vắng: không có điểm</span>' if v else _pl(c),s_) for n,c,s_,v in [('Trần Gia Hân','4','Đủ',False),('Đỗ Phương Thảo','3','Chưa đủ',False),('Bùi Tuệ Minh','','Vắng có phép, không chấm',True),('Vũ Hải Đăng','','Chưa chấm',False)])
pc=('<div class="kg" style="width:1440px;height:900px;display:flex;background:var(--bg-page);overflow:hidden;position:relative">'
 '<aside aria-label="Menu" style="width:72px;background:var(--neutral-900,#211C16);display:flex;flex-direction:column;align-items:center;gap:18px;padding:16px 0;color:#fff">'+''.join('<button class="hmt-iconbtn" type="button" aria-label="%s" data-toast="Chuyển sang: %s" style="color:#fff;%s">%s</button>'%(n,n,'background:rgba(255,255,255,.14)' if n=='Hôm nay' else '',ic(I[i])) for n,i in TABS)+'</aside>'
 '<main style="flex:1;min-width:0;display:flex;flex-direction:column"><div style="padding:16px 24px;background:var(--bg-surface);border-bottom:1px solid var(--divider)"><div class="hmt-help" style="margin:0">Hôm nay › Buổi dạy</div><h1 style="font-family:var(--font-heading);font-size:22px;margin:4px 0 0">Đại số 9 · cơ bản A · Buổi 5 · 24/10 18:00</h1></div>'
 '<div style="flex:1;display:flex;gap:16px;padding:16px 24px;min-height:0">'
 '<section style="width:420px;display:flex;flex-direction:column;gap:12px"><div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:8px"><div style="display:flex;justify-content:space-between"><b>Tiến độ</b><b class="hmt-num">2/4 bước</b></div><div style="height:6px;background:var(--bg-subtle);border-radius:3px"><div style="width:50%;height:100%;background:var(--brand-500);border-radius:3px"></div></div><div class="hmt-help" style="display:flex;gap:6px;align-items:center">'+ic(I['clock'])+'Hạn hoàn tất 25/10 03:30 · còn 5 giờ</div></div><div class="hmt-box" style="padding:0;overflow:hidden">'+left+'</div><button class="hmt-btn hmt-btn-primary hmt-btn-lg" type="button" data-open="gv09">Kiểm còn thiếu</button></section>'
 '<section class="hmt-box" style="flex:1;min-width:0;padding:16px"><b style="font-size:16px;display:block;margin-bottom:10px">Bước 3 · Chấm nhận xét từng em</b><div class="slot" style="margin-bottom:12px">Nội dung bước đang chọn hiện ở đây (màn GV-05 đến GV-08). Ví dụ bên dưới.</div><div class="hmt-table-wrap"><table class="hmt-table"><thead><tr><th>Học sinh</th><th>Thái độ</th><th>Trạng thái</th></tr></thead><tbody>'+rows+'</tbody></table></div></section>'
 '</div></main>'+gv09(520)+'</div>')
FRAMES['KG_danh_sach_buoc_pc']=('KG · Danh sách bước (laptop, hai cột)',1440,900,page('kg','KG · Danh sách bước (laptop, hai cột)',1440,900,pc))
# ---- K14
GRP=[('Thái độ',['Tập trung','Chủ động','Tinh thần học tập']),('Kiến thức',['Nắm kiến thức','Hiểu bản chất','Ghi nhớ']),('Vận dụng',['Nội dung 1','Nội dung 2'])]
NC=sum(len(g[1]) for g in GRP)
FLAT=[c for g in GRP for c in g[1]]
STU=[('Trần Gia Hân','Có mặt',['4','5','4','5','4','4','4','5'],'Con tập trung tốt, cần ôn thêm phần ghi nhớ.'),
     ('Đỗ Phương Thảo','Có mặt',['3','3','4','','','','',''],''),
     ('Bùi Tuệ Minh','Vắng có phép',['']*NC,''),
     ('Vũ Hải Đăng','Có mặt',['']*NC,'')]
th1='<th rowspan="2" style="position:sticky;left:0;z-index:2;background:var(--bg-subtle);min-width:170px">Học sinh</th>'+''.join('<th colspan="%d" style="text-align:center;border-left:1px solid var(--divider)">%s ▸ %d</th>'%(len(g[1]),g[0],len(g[1])) for g in GRP)+'<th rowspan="2" style="min-width:300px;border-left:1px solid var(--divider)">Lời nhắn phụ huynh <span class="hmt-req">*</span></th>'
th2=''.join('<th style="text-align:center;min-width:72px;font-weight:500;font-size:11.5px;white-space:normal;line-height:1.25%s">%s</th>'%(';border-left:1px solid var(--divider)' if ci in (0,3,6) else '',c) for ci,c in enumerate(FLAT))
tr=''
for r,(n,st,v,msg) in enumerate(STU):
    absent=st.startswith('Vắng')
    tr+='<tr data-r="%d"%s><td style="position:sticky;left:0;z-index:1;background:var(--bg-surface)"><b>%s</b><div style="margin-top:2px"><span class="hmt-tag %s">%s</span></div></td>'%(r,' data-absent="1" style="opacity:.55"' if absent else '',n,'' if absent else 'hmt-tag-success',st)
    for c,x in enumerate(v):
        tr+='<td style="text-align:center%s"><input class="c" inputmode="numeric" maxlength="1" aria-label="%s, %s" data-r="%d" data-c="%d" value="%s"%s></td>'%(';border-left:1px solid var(--divider)' if c in (0,3,6) else '',n,FLAT[c],r,c,x,' disabled' if absent else '')
    if absent: tr+='<td style="border-left:1px solid var(--divider)"><span class="hmt-help" style="margin:0">Vắng: không chấm, không nhập được</span></td></tr>'
    else: tr+='<td style="border-left:1px solid var(--divider)"><input class="hmt-input m" style="width:100%%" placeholder="Bắt buộc với em có mặt" aria-label="Lời nhắn phụ huynh, %s" aria-required="true" value="%s"></td></tr>'%(n,msg)
LV=['Rất yếu','Yếu','Trung bình','Khá','Tốt']
dlg14=('<div class="hmt-scrim" data-dlg="roi" style="position:absolute;inset:0;z-index:50;align-items:center;justify-content:center;padding:0;display:none"><div class="hmt-dialog" role="dialog" aria-label="Chưa lưu thay đổi" style="width:460px;flex:0 0 460px">'
 '<div class="hmt-dialog-h"><h2>Chưa lưu thay đổi</h2><button class="hmt-iconbtn x" type="button" aria-label="Đóng" data-close="1">'+ic('<path d="M18 6 6 18"/><path d="m6 6 12 12"/>')+'</button></div>'
 '<div class="hmt-dialog-b"><p style="margin:0;font-size:14px;line-height:1.55">Bạn đã sửa điểm hoặc lời nhắn nhưng chưa bấm Lưu. Rời màn bây giờ thì các thay đổi này mất.</p></div>'
 '<div class="hmt-dialog-f"><button class="hmt-btn" type="button" data-leave-ok="1">Rời đi, bỏ thay đổi</button><button class="hmt-btn hmt-btn-primary" type="button" data-close="1">Ở lại để lưu</button></div></div></div>')
k14=('<div class="k14" style="width:1440px;height:900px;display:flex;background:var(--bg-page);overflow:hidden;position:relative">'
 '<aside aria-label="Menu" style="width:72px;background:var(--neutral-900,#211C16);display:flex;flex-direction:column;align-items:center;gap:18px;padding:16px 0;color:#fff">'+''.join('<button class="hmt-iconbtn" type="button" aria-label="%s" data-nav="Chuyển sang: %s" style="color:#fff;%s">%s</button>'%(n,n,'background:rgba(255,255,255,.14)' if n=='Hôm nay' else '',ic(I[i])) for n,i in TABS)+'</aside>'
 '<main style="flex:1;min-width:0;display:flex;flex-direction:column"><div style="padding:16px 24px;background:var(--bg-surface);border-bottom:1px solid var(--divider);display:flex;align-items:center;gap:16px"><div style="flex:1"><div class="hmt-help" style="margin:0">Hôm nay › <button type="button" data-nav="Về các bước của buổi (màn GV-04)." style="border:0;background:none;padding:0;font:inherit;color:inherit;text-decoration:underline;cursor:pointer">Buổi dạy</button> › Chấm nhận xét</div><h1 style="font-family:var(--font-heading);font-size:22px;margin:4px 0 0">Chấm nhận xét · Đại số 9 · cơ bản A · Buổi 5</h1></div><span data-dirty class="hmt-help" style="margin:0;display:none">Chưa lưu</span><b class="hmt-num" data-count>Đủ 1/3 em có mặt</b><button class="hmt-btn hmt-btn-primary" type="button" data-save="1" data-ok="Đã lưu cả bảng chấm nhận xét.">Lưu</button></div>'
 '<div style="flex:1;display:flex;gap:16px;padding:16px 24px;min-height:0"><section class="hmt-box" style="flex:1;min-width:0;padding:0;display:flex;flex-direction:column"><div style="flex:1;overflow:auto"><table class="hmt-table" style="min-width:1180px;border-collapse:separate;border-spacing:0"><thead><tr>'+th1+'</tr><tr>'+th2+'</tr></thead><tbody>'+tr+'</tbody></table></div><div class="hmt-help" style="padding:10px 16px;margin:0;border-top:1px solid var(--divider)">Gõ 1–5, tự sang ô bên phải. Mũi tên đi theo hàng, cột; Tab sang ô kế. Ô trống là chưa chấm, khác điểm 0. Em có mặt cần đủ điểm và lời nhắn; em vắng không phải chấm. Không tự lưu: bấm Lưu.</div></section>'
 '<aside class="hmt-box" style="width:340px;padding:16px;display:flex;flex-direction:column;gap:10px"><b>Ngăn chi tiết</b><div class="hmt-help" style="margin:0" data-side>Chọn một ô để xem mô tả mức.</div><ol style="margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:6px" data-lv>'+''.join('<li data-lv%d style="padding:8px 10px;border:1px solid var(--divider);border-radius:6px;font-size:13px"><b>Mức %d</b> · %s</li>'%(i+1,i+1,l) for i,l in enumerate(LV))+'</ol><span class="hmt-help" style="margin:0">Ví dụ giả. Mô tả thật theo môn nhập ở CH-07.</span></aside>'
 '</div></main>'+dlg14+'</div>')
extra=r"""
    const cells = () => Array.from(root.querySelectorAll('input.c:not(:disabled)'));
    let dirty = false; const setDirty = v => { dirty = v; const d = root.querySelector('[data-dirty]'); if (d) d.style.display = v ? '' : 'none'; };
    const upd = () => { let ok = 0, tot = 0; root.querySelectorAll('tbody tr').forEach(tr => { if (tr.hasAttribute('data-absent')) return; tot++; const cs = tr.querySelectorAll('input.c'); const m = tr.querySelector('input.m'); if (Array.from(cs).every(i => i.value) && m && m.value.trim()) ok++; }); const c = root.querySelector('[data-count]'); if (c) c.textContent = 'Đủ ' + ok + '/' + tot + ' em có mặt'; };
    root.addEventListener('input', ev => { const i = ev.target.closest('input.c'); if (!i) { if (ev.target.closest('input.m')) { setDirty(true); upd(); } return; } i.value = i.value.replace(/[^1-5]/g, '').slice(0, 1); setDirty(true); upd(); if (i.value) { const r = Array.from(root.querySelectorAll('input.c:not(:disabled)[data-r="' + i.dataset.r + '"]')); const n = r[r.indexOf(i) + 1]; if (n) n.focus(); } });
    root.addEventListener('focusin', ev => { const i = ev.target.closest('input.c'); if (!i) return; root.querySelectorAll('tr.cur').forEach(t => t.classList.remove('cur')); i.closest('tr').classList.add('cur'); root.querySelector('[data-side]').textContent = i.getAttribute('aria-label') + (i.value ? ' · mức ' + i.value : ' · chưa chấm'); root.querySelectorAll('[data-lv] li').forEach(li => { li.style.background = ''; li.style.borderColor = ''; }); const l = root.querySelector('[data-lv' + i.value + ']'); if (i.value && l) { l.style.background = 'var(--brand-50,#FDF1EA)'; l.style.borderColor = 'var(--brand-500)'; } });
    root.addEventListener('keydown', ev => { const i = ev.target.closest('input.c'); if (!i) return; const r = +i.dataset.r, c = +i.dataset.c; const all = cells(); let t = null; if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') { const row = all.filter(x => +x.dataset.r === r); t = row[row.indexOf(i) + (ev.key === 'ArrowRight' ? 1 : -1)]; } else if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') { const col = all.filter(x => +x.dataset.c === c); t = col[col.indexOf(i) + (ev.key === 'ArrowDown' ? 1 : -1)]; } if (t) { ev.preventDefault(); t.focus(); } });
    root.addEventListener('click', ev => { const nv = ev.target.closest('[data-nav]'); if (!nv) return; ev.stopPropagation(); if (dirty) { root.querySelector('[data-dlg="roi"]').style.display = 'flex'; } else toast(nv.getAttribute('data-nav')); }, true);
    root.addEventListener('click', ev => { if (ev.target.closest('[data-leave-ok]')) { root.querySelector('[data-dlg="roi"]').style.display = 'none'; setDirty(false); toast('Đã rời màn, bỏ thay đổi chưa lưu.'); } if (ev.target.closest('[data-save]')) setTimeout(() => setDirty(false), 950); });
"""
FRAMES['KG_K14']=('KG · K14 Bảng chấm nhanh (laptop)',1440,900,page('k14','KG · K14 Bảng chấm nhanh (laptop)',1440,900,k14,extra))
if __name__=='__main__':
    for k,(t,w,h,html) in FRAMES.items(): open(OUT+k+'.dc.html','w',encoding='utf-8').write(html)
    print(list(FRAMES))
