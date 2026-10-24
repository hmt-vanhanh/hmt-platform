# -*- coding: utf-8 -*-
# LOP-08 Lịch tuần cơ sở: dựng các trạng thái từ khuôn K5b (ngày·phòng, ngày·giáo viên, tuần, trống, tải, không quyền)
import re,sys
P='nv/project/'
base=open(P+'K5b.dc.html',encoding='utf-8').read()
WARN='<svg class="hmt-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3" /> <path d="M12 9v4" /> <path d="M12 17h.01" /></svg>'
COL={'n':('var(--divider)','var(--bg-surface)'),'g':('var(--brand-500)','var(--bg-surface)'),'r':('var(--info-text,#2563eb)','var(--bg-surface)'),'w':('var(--warning-text)','var(--warning-bg)')}
def ev(kind,top,h,name,l2,t,left='3px',right='3px',title=''):
    b,bg=COL[kind]
    ic=WARN if kind=='w' else ''
    return ('<a class="hmt-ev" href="#" data-ev="1" style="top:%spx;height:%spx;left:%s;right:%s;background:%s;border:1px solid %s;border-left:4px solid %s;" title="%s"><b>%s%s</b><span>%s</span><span class="t">%s</span></a>'%(top,h,left,right,bg,b,b,title or name+' · '+l2+' · '+t,ic,name,l2,t))
def hm(x): h,m=x.split(':'); return int(h)+int(m)/60
def pos(a,b,y0,ph):
    return round((hm(a)-y0)*ph),round((hm(b)-hm(a))*ph-2)
def dayev(kind,a,b,name,l2,left='3px',right='3px'):
    t,h=pos(a,b,16,64); return ev(kind,t,h,name,l2,a+'–'+b,left,right)
def weekev(kind,a,b,name,l2,left='3px',right='3px'):
    t,h=pos(a,b,8,40); return ev(kind,t,h,name,l2,a+'–'+b,left,right)
LINES64='background-image:repeating-linear-gradient(to bottom,var(--bg-subtle) 0 1px,transparent 1px 64px)'
LINES40='background-image:repeating-linear-gradient(to bottom,var(--bg-subtle) 0 1px,transparent 1px 40px)'
def grid(cols,ncol,timelabels,height,lines,heads):
    out='<div class="hmt-calv-grid" style="grid-template-columns:56px repeat(%d,minmax(0,1fr))"><div class="hmt-calv-corner"></div>'%ncol
    out+=''.join('<div class="hmt-calv-h res"><b style="font-size:14px">%s</b><span>%s</span></div>'%h for h in heads)
    out+='<div class="hmt-calv-time" style="height:%dpx">%s</div>'%(height,''.join('<span style="top:%dpx">%s</span>'%(t,l) for t,l in timelabels))
    out+=''.join('<div class="hmt-calv-col" style="height:%dpx;%s">%s</div>'%(height,lines,c) for c in cols)
    return out+'</div>'
T64=[(64,'17:00'),(128,'18:00'),(192,'19:00'),(256,'20:00'),(320,'21:00'),(384,'22:00')]
T40=[((h-8)*40,'%02d:00'%h) for h in range(9,23)]
# --- ngày · theo phòng
ROOM=[('P101','Sức chứa 20'),('P102','Sức chứa 16'),('P201','Sức chứa 24'),('P202','Sức chứa 12'),('P203','Sức chứa 30')]
ng_phong=grid([
  dayev('g','17:30','19:00','Lớp A · Toán 9','Cô Lan')+dayev('n','19:30','21:00','Lớp B · Toán 8','Cô Mai'),
  dayev('w','17:30','19:00','Lớp C · Toán 7 · Trùng GV','Thầy Hùng')+dayev('n','19:30','21:00','Lớp D · Anh 6','Cô Hạnh'),
  dayev('r','18:00','19:30','Lớp E · Toán 7','Cô Mai')+dayev('g','19:45','21:15','Lớp J · Toán 9','Cô Lan'),
  dayev('w','17:30','19:00','Lớp G · Văn 9','Thầy Tú',right='50%')+dayev('w','18:00','19:30','Lớp H · Toán 6','Cô Hạnh',left='50%'),
  dayev('w','18:00','19:30','Lớp I · Toán 8 · Trùng GV','Thầy Hùng')],5,T64,384,LINES64,ROOM)
POP_ROOM=('<div class="hmt-pop8" style="position:absolute;left:760px;top:420px;z-index:20;width:300px;background:var(--bg-surface);border:1px solid var(--divider);border-radius:var(--radius-md);box-shadow:var(--shadow-md);padding:12px;display:flex;flex-direction:column;gap:8px"><b style="font-size:13px">Lớp G · Văn 9 · Cảnh báo trùng phòng</b><span class="hmt-help" style="margin:0">P202 17:30–19:00 trùng với Lớp H · Toán 6 (18:00–19:30). Chỉ cảnh báo, không chặn. Mở buổi nếu muốn dời phòng hoặc giờ.</span><div style="display:flex;gap:8px"><button class="hmt-btn hmt-btn-primary" type="button" data-open8="1">Mở buổi</button><button class="hmt-btn" type="button" data-open8="1">Mở buổi Lớp H</button></div></div>')
# --- ngày · theo giáo viên
GV=[('Cô Lan','Toán'),('Cô Mai','Toán'),('Thầy Hùng','Toán'),('Cô Hạnh','Toán, Anh'),('Thầy Tú','Văn')]
ng_gv=grid([
  dayev('g','17:30','19:00','Lớp A · Toán 9','P101')+dayev('g','19:45','21:15','Lớp J · Toán 9','P201'),
  dayev('r','18:00','19:30','Lớp E · Toán 7','P201')+dayev('n','19:30','21:00','Lớp B · Toán 8','P101'),
  dayev('w','17:30','19:00','Lớp C · Toán 7 · Trùng GV','P102',right='50%')+dayev('w','18:00','19:30','Lớp I · Toán 8 · Trùng GV','P203',left='50%'),
  dayev('w','18:00','19:30','Lớp H · Toán 6','P202')+dayev('n','19:30','21:00','Lớp D · Anh 6','P102'),
  dayev('w','17:30','19:00','Lớp G · Văn 9','P202')],5,T64,384,LINES64,GV)
POP_GV=('<div class="hmt-pop8" style="position:absolute;left:560px;top:300px;z-index:20;width:300px;background:var(--bg-surface);border:1px solid var(--divider);border-radius:var(--radius-md);box-shadow:var(--shadow-md);padding:12px;display:flex;flex-direction:column;gap:8px"><b style="font-size:13px">Lớp C · Toán 7 · Cảnh báo trùng giáo viên</b><span class="hmt-help" style="margin:0">Thầy Hùng 17:30–19:00 trùng với Lớp I · Toán 8 (18:00–19:30). Chỉ cảnh báo, không chặn. Mở buổi nếu muốn đổi giáo viên hoặc giờ.</span><div style="display:flex;gap:8px"><button class="hmt-btn hmt-btn-primary" type="button" data-open8="1">Mở buổi</button><button class="hmt-btn" type="button" data-open8="1">Mở buổi Lớp I</button></div></div>')
# --- tuần
DAYS=[('Thứ 2','12/10'),('Thứ 3','13/10'),('Thứ 4','14/10'),('Thứ 5','15/10'),('Thứ 6','16/10'),('Thứ 7','17/10'),('Chủ nhật','18/10')]
tu_phong=grid([
  weekev('r','18:00','19:30','Lớp E · Toán 7','Cô Mai'),
  weekev('r','18:00','19:30','Lớp E · Toán 7','Cô Mai')+weekev('g','19:45','21:15','Lớp J · Toán 9','Cô Lan'),
  weekev('n','17:30','19:00','Lớp K · Anh 7','Cô Phương'),
  weekev('r','18:00','19:30','Lớp E · Toán 7','Cô Mai'),
  weekev('g','19:45','21:15','Lớp J · Toán 9','Cô Lan'),
  weekev('n','08:00','09:30','Lớp L · Toán 9','Cô Lan')+weekev('n','09:45','11:15','Lớp M · Văn 8','Thầy Tú'),
  ''],7,T40,560,LINES40,DAYS)
tu_gv=grid([
  weekev('g','17:30','19:00','Lớp A · Toán 9','P101'),
  weekev('g','17:30','19:00','Lớp A · Toán 9','P101')+weekev('g','19:45','21:15','Lớp J · Toán 9','P201'),
  '',
  weekev('g','19:45','21:15','Lớp J · Toán 9','P201'),
  weekev('g','17:30','19:00','Lớp A · Toán 9','P101'),
  weekev('n','08:00','09:30','Lớp L · Toán 9','P201'),
  ''],7,T40,560,LINES40,DAYS)
BARS={'ngay':'<h2 data-title="1">Thứ Ba, 13/10/2026</h2>'}
def seg(lbl,items,sel):
    return '<div class="hmt-seg" role="group" aria-label="%s">%s</div>'%(lbl,''.join('<button type="button" data-k="%s" aria-pressed="%s">%s</button>'%(k,'true' if k==sel else 'false',t) for k,t in items))
def bar(scope,by):
    return ('<div class="hmt-calv-bar"><button class="hmt-btn" type="button" data-nav="Hôm nay">Hôm nay</button><button class="hmt-iconbtn" type="button" aria-label="Trước" data-nav="Trước"><svg class="hmt-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="m15 18-6-6 6-6" /></svg></button><button class="hmt-iconbtn" type="button" aria-label="Sau" data-nav="Sau"><svg class="hmt-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="m9 18 6-6-6-6" /></svg></button><h2 data-title="1">%s</h2><div class="end">%s%s</div></div>'
            %('Thứ Ba, 13/10/2026' if scope=='ngay' else 'Tuần 12/10 – 18/10/2026',seg('Phạm vi',[('ngay','Ngày'),('tuan','Tuần')],scope),seg('Xếp theo',[('phong','Theo phòng'),('gv','Theo giáo viên')],by)))
LEG=('<div class="hmt-calv-legend"><span><i style="background:var(--bg-surface);border:1px solid var(--divider);border-left:4px solid var(--divider)"></i>Buổi học</span><span><i style="background:var(--bg-surface);border:1px solid var(--brand-500);border-left:4px solid var(--brand-500)"></i>Cùng nhóm: cùng màu viền</span><span><i style="background:var(--bg-surface);border:1px solid var(--info-text,#2563eb);border-left:4px solid var(--info-text,#2563eb)"></i>Luân phiên: không báo trùng</span><span><i style="background:var(--warning-bg);border:1px solid var(--warning-text);border-left:4px solid var(--warning-text)"></i>Cảnh báo trùng phòng hoặc giáo viên (không chặn)</span></div>')
EMPTYBOX=lambda msg:('<div class="hmt-box hmt-empty" style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:32px 20px;text-align:center;min-height:300px;margin:var(--space-4)"><span style="color:var(--text-secondary)"><svg class="hmt-ic hmt-ic-lg" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 2v4M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/></svg></span><b style="color:var(--text-primary);font-size:15px">%s</b><span class="hmt-help" style="max-width:460px">Đổi ngày, tuần hoặc bỏ bớt điều kiện lọc để xem buổi khác. Buổi học tự sinh khi lớp được duyệt (R-LOP-03).</span></div>'%msg)
JS='''
  componentDidMount() {
    const root = document.querySelector('.lop08'); if (!root) return;
    const MODE = root.getAttribute('data-mode'); const st = { scope: root.getAttribute('data-scope'), by: root.getAttribute('data-by') };
    const toast = m => { let t = root.querySelector('.ix-toast'); if (!t) { t = document.createElement('div'); t.className = 'ix-toast'; root.appendChild(t); } t.textContent = m; t.classList.add('on'); clearTimeout(t._t); t._t = setTimeout(() => t.classList.remove('on'), 2600); };
    const TT = { ngay: 'Thứ Ba, 13/10/2026', tuan: 'Tuần 12/10 – 18/10/2026' };
    function sync() {
      const key = st.scope + '-' + st.by;
      root.querySelectorAll('[data-panel]').forEach(p => { p.style.display = (MODE === 'trong' ? p.getAttribute('data-panel') === 'trong' : p.getAttribute('data-panel') === key) ? '' : 'none'; });
      root.querySelectorAll('.hmt-seg button').forEach(b => { const k = b.getAttribute('data-k'); b.setAttribute('aria-pressed', (k === st.scope || k === st.by) ? 'true' : 'false'); });
      const h = root.querySelector('[data-title]'); if (h) h.textContent = MODE === 'trong' && st.scope === 'ngay' ? 'Chủ nhật, 18/10/2026' : TT[st.scope];
      const chip = root.querySelector('[data-chip]'); if (chip) { chip.style.display = st.scope === 'tuan' ? '' : 'none'; chip.querySelector('span').innerHTML = st.by === 'phong' ? '<b>Phòng:</b> P201' : '<b>Giáo viên:</b> Cô Lan'; }
    }
    root.addEventListener('click', ev => {
      const b = ev.target.closest('.hmt-seg button'); if (b) { const k = b.getAttribute('data-k'); if (k === 'ngay' || k === 'tuan') st.scope = k; else st.by = k; sync(); return; }
      const e = ev.target.closest('[data-ev]'); if (e) { ev.preventDefault(); toast('Mở buổi (màn BUOI-02).'); return; }
      if (ev.target.closest('[data-open8]')) { toast('Mở buổi (màn BUOI-02).'); return; }
      const n = ev.target.closest('[data-nav]'); if (n) { toast('Xem ' + n.getAttribute('data-nav').toLowerCase() + ' (dữ liệu mẫu, chỉ đổi nhãn ở bản code).'); return; }
      if (ev.target.closest('[data-act="home"]')) toast('Về trang chủ.');
    });
    sync();
  }
'''
CSS='.ix-toast{position:absolute;left:50%;bottom:24px;transform:translateX(-50%);background:var(--neutral-900,#211C16);color:#fff;padding:10px 16px;border-radius:8px;font-size:13px;opacity:0;pointer-events:none;transition:opacity .15s;z-index:90}.ix-toast.on{opacity:1}.hmt-ev{cursor:pointer}.sk{display:block;border-radius:6px;background:linear-gradient(90deg,var(--bg-subtle) 25%,var(--divider) 37%,var(--bg-subtle) 63%);background-size:400% 100%;animation:skm 1.4s ease infinite}@keyframes skm{0%{background-position:100% 50%}100%{background-position:0 50%}}'
def build(name,mode,scope,by,popover):
    s=base
    i=s.find('<div class="hmt-content"'); assert i>0
    head=s[:i]
    tail=s[s.find('\n</x-dc>'):]
    head=head.replace('<div class="hmt-app hmt-app-fixed">','<div class="hmt-app hmt-app-fixed lop08" data-mode="%s" data-scope="%s" data-by="%s">'%(mode,scope,by),1)
    head=head.replace('</style>',CSS+'</style>',1)
    # chip bổ sung cho dạng tuần (ẩn ở dạng ngày)
    chip='<span class="hmt-chip hmt-chip-f" data-chip="1" style="display:none"><span><b>Phòng:</b> P201</span><button type="button" aria-label="Bỏ điều kiện"><svg class="hmt-ic " viewBox="0 0 24 24" aria-hidden="true"><path d="M18 6 6 18" /> <path d="m6 6 12 12" /></svg></button></span>'
    k=head.find('<div class="end"><button class="hmt-btn hmt-btn-text" type="button">Xoá tất cả')
    head=head[:k]+chip+head[k:]
    if mode=='tai':
        inner=('<div class="hmt-content" aria-busy="true" aria-label="Đang tải" style="min-height:0;overflow:auto"><div class="hmt-box" style="overflow:hidden;margin:var(--space-4);padding:16px"><div style="display:flex;gap:10px;margin-bottom:14px"><i class="sk" style="width:90px;height:28px"></i><i class="sk" style="width:28px;height:28px"></i><i class="sk" style="width:28px;height:28px"></i><i class="sk" style="width:200px;height:28px"></i></div><div style="display:grid;grid-template-columns:56px repeat(5,1fr);gap:10px">'
               +'<i class="sk" style="height:34px"></i>'*6+''.join('<i class="sk" style="height:24px;width:40px"></i>'+'<i class="sk" style="height:%dpx"></i>'*0 for _ in range(0))
               +''.join('<i class="sk" style="height:18px;width:36px"></i>'+''.join('<i class="sk" style="height:%dpx"></i>'%h for h in hs) for hs in [(60,0,60,0,50),(0,56,0,60,0),(70,0,50,0,0),(0,60,0,56,60)])
               +'</div></div></div>')
        return head+inner+'</div></div>'+tail
    if mode=='quyen':
        inner=('<div class="hmt-content" style="min-height:0;overflow:auto"><div class="hmt-box hmt-empty" style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:48px 20px;text-align:center;min-height:420px;margin:var(--space-6) auto;max-width:560px"><span style="color:var(--text-secondary)"><svg class="hmt-ic hmt-ic-lg" viewBox="0 0 24 24" aria-hidden="true"><rect width="18" height="11" x="3" y="11" rx="2" ry="2" /> <path d="M7 11V7a5 5 0 0 1 10 0v4" /></svg></span><b style="color:var(--text-primary);font-size:16px;font-family:var(--font-heading)">Bạn không có quyền xem lịch tuần cơ sở</b><span class="hmt-help" style="max-width:420px">Vai trò Giáo viên xem lịch dạy của mình ở cổng giáo viên, không xem lịch cả cơ sở ở CRM. Nếu cần xem, hãy liên hệ quản trị viên của trung tâm.</span><button class="hmt-btn hmt-btn-primary" type="button" data-act="home">Về trang chủ</button></div></div>')
        return head+inner+'</div></div>'+tail
    panels=''
    if mode=='trong':
        panels='<div data-panel="trong">'+EMPTYBOX('Không có buổi nào trong khoảng thời gian này')+'</div>'
    else:
        panels=('<div data-panel="ngay-phong">'+ng_phong+(POP_ROOM if popover=='room' else '')+'</div>'
                '<div data-panel="ngay-gv" style="display:none">'+ng_gv+(POP_GV if popover=='gv' else '')+'</div>'
                '<div data-panel="tuan-phong" style="display:none">'+tu_phong+'</div>'
                '<div data-panel="tuan-gv" style="display:none">'+tu_gv+'</div>')
    inner='<div class="hmt-content" style="min-height:0;overflow:auto"><div class="hmt-calv" style="overflow:visible;position:relative">'+bar(scope,by)+LEG+panels+'</div></div>'
    out=head+inner+'</div></div>'+tail
    out=out.replace('  renderVals() {\n    return { yes: true };\n  }','  renderVals() {\n    return { yes: true };\n  }'+JS)
    return out
FR=[('LOP08','ok','ngay','phong','room','LOP-08 · Lịch tuần cơ sở · Ngày, theo phòng (cảnh báo trùng phòng, trùng giáo viên)'),
    ('LOP08_gv','ok','ngay','gv','gv','LOP-08 · Lịch tuần cơ sở · Ngày, theo giáo viên (cảnh báo trùng giáo viên)'),
    ('LOP08_tuan','ok','tuan','phong','','LOP-08 · Lịch tuần cơ sở · Tuần (theo phòng, theo giáo viên)'),
    ('LOP08_trong','trong','ngay','phong','','LOP-08 · Lịch tuần cơ sở · Không có buổi'),
    ('LOP08_tai','tai','ngay','phong','','LOP-08 · Lịch tuần cơ sở · Đang tải'),
    ('LOP08_quyen','quyen','ngay','phong','','LOP-08 · Lịch tuần cơ sở · Không có quyền')]
if __name__=='__main__':
    for n,m,sc,by,po,t in FR:
        open(P+n+'.dc.html','w',encoding='utf-8').write(build(n,m,sc,by,po))
    print('ok')
