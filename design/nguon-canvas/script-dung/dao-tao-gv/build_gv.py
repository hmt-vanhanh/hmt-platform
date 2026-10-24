# -*- coding: utf-8 -*-
# Cổng Giáo viên (điện thoại), dựng từ khuôn K12 điện thoại: GV-05 Điểm danh, GV-08 Chấm BTVN buổi trước
import re
P='nv/project/'
mb=open(P+'K12.dc.html',encoding='utf-8').read()
HEAD=mb[:mb.find('<div class="k12"')]
SCR=mb[mb.find('<script type="text/x-dc"'):mb.find('class Component')]
TAIL='\n</x-dc>\n'
BACK='<svg class="hmt-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="m15 18-6-6 6-6" /></svg>'
CSS='.ix-toast{position:absolute;left:50%;bottom:76px;transform:translateX(-50%);background:var(--neutral-900,#211C16);color:#fff;padding:10px 14px;border-radius:8px;font-size:13px;opacity:0;pointer-events:none;transition:opacity .15s;z-index:60;max-width:340px;text-align:center}.ix-toast.on{opacity:1}.sk{display:block;border-radius:6px;background:linear-gradient(90deg,var(--bg-subtle) 25%,var(--divider) 37%,var(--bg-subtle) 63%);background-size:400% 100%;animation:skm 1.4s ease infinite}@keyframes skm{0%{background-position:100% 50%}100%{background-position:0 50%}}'
JS='''
  componentDidMount() {
    const root = document.querySelector('.gvm'); if (!root) return;
    const toast = m => { let t = root.querySelector('.ix-toast'); if (!t) { t = document.createElement('div'); t.className = 'ix-toast'; root.appendChild(t); } t.textContent = m; t.classList.add('on'); clearTimeout(t._t); t._t = setTimeout(() => t.classList.remove('on'), 2600); };
    const done = () => { const cards = root.querySelectorAll('[data-card]'); let n = 0; cards.forEach(c => { if (c.querySelector('.hmt-pills[data-main] button[aria-pressed=true]')) n++; });
      const c = root.querySelector('[data-count]'); if (c && cards.length) { c.textContent = n + '/' + cards.length; const bar = root.querySelector('[data-bar]'); if (bar) bar.style.width = Math.round(100 * n / cards.length) + '%'; } };
    const NOTE = { 'Nộp sau': 'Chờ cập nhật ở buổi sau. Sửa điểm được mà không mở lại buổi cũ (R-GV-11).', 'Không áp dụng': 'Vắng buổi giao bài, hoặc giáo viên miễn (R-GV-11).', 'Không làm': 'Không tính điểm 0: tách khỏi điểm trung bình (R-GV-12).' };
    root.addEventListener('click', ev => {
      const p = ev.target.closest('.hmt-pills button');
      if (p) {
        const grp = p.parentElement; const on = p.getAttribute('aria-pressed') === 'true';
        grp.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', 'false')); p.setAttribute('aria-pressed', on ? 'false' : 'true');
        const card = p.closest('[data-card]');
        if (card && grp.hasAttribute('data-main') && card.querySelector('[data-score-row]')) {
          const v = on ? '' : p.textContent.trim(); const sr = card.querySelector('[data-score-row]'); const nt = card.querySelector('[data-note]');
          const needScore = v === 'Đã chấm' || v === 'Làm chưa xong';
          sr.style.display = needScore ? '' : 'none'; if (!needScore) sr.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', 'false'));
          nt.textContent = NOTE[v] || ''; nt.style.display = NOTE[v] ? '' : 'none';
        }
        done(); return;
      }
      const tb = ev.target.closest('[data-toast]'); if (tb) { toast(tb.getAttribute('data-toast')); return; }
      const b = ev.target.closest('[data-save]');
      if (b && !b.disabled) {
        const old = b.textContent; b.disabled = true; b.setAttribute('aria-disabled', 'true'); b.textContent = 'Đang lưu…';
        setTimeout(() => { b.disabled = false; b.setAttribute('aria-disabled', 'false'); b.textContent = old; toast(b.getAttribute('data-ok')); }, 900);
      }
    });
    done();
  }
'''
def pills(opts,cur,main=True,small=False):
    st='min-height:40px;padding:0 12px' if not small else 'min-height:40px;min-width:44px;padding:0 10px'
    return '<div class="hmt-pills" role="group" aria-label="%s" %sstyle="flex-wrap:wrap;gap:6px">'%('Trạng thái' if main else 'Điểm 1 đến 5','data-main ' if main else '')+''.join('<button type="button" aria-pressed="%s" style="%s">%s</button>'%('true' if o==cur else 'false',st,o) for o in opts)+'</div>'
def shell(title,sub,count,pct,body,foot,toast_back):
    h=('<div class="gvm" style="width:390px;height:844px;display:flex;flex-direction:column;background:var(--bg-page);overflow:hidden;position:relative">'
       '<div style="display:flex;align-items:center;gap:8px;padding:10px 12px;background:var(--bg-surface);border-bottom:1px solid var(--divider)"><button class="hmt-iconbtn" type="button" aria-label="Quay lại" data-toast="%s">%s</button><div style="flex:1;min-width:0"><b style="font-size:16px;display:block">%s</b><span class="hmt-help" style="margin:0">%s</span></div>%s</div>'
       '<div style="height:4px;background:var(--bg-subtle)"><div data-bar style="height:100%%;width:%d%%;background:var(--brand-500)"></div></div>'
       '<div style="flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:10px">%s</div>%s</div>')%(toast_back,BACK,title,sub,count,pct,body,foot)
    return h
def page(inner,title):
    s=HEAD.replace('<title>K12 · Tác vụ từng bước (điện thoại)</title>','<title>%s</title>'%title).replace('</style>',CSS+'</style>',1)+inner+TAIL
    return s+SCR+'class Component extends DCLogic {\n  renderVals() { return { yes: true }; }'+JS+'\n}\n</script>\n</body>\n</html>\n'
CNT=lambda a,b:'<b class="hmt-num" style="font-size:14px" data-count>%d/%d</b>'%(a,b)
FOOT=lambda lbl,ok:'<div style="padding:10px 12px 14px;background:var(--bg-surface);border-top:1px solid var(--divider)"><button class="hmt-btn hmt-btn-primary hmt-btn-lg" type="button" data-save="1" data-ok="%s" style="width:100%%;min-height:48px">%s</button></div>'%(ok,lbl)
BOX='<div class="hmt-box" data-card="1" style="padding:12px;display:flex;flex-direction:column;gap:10px">'
def name(n,c): return '<div style="display:flex;justify-content:space-between;align-items:baseline"><b style="font-size:15px">%s</b><span class="hmt-help" style="margin:0">%s</span></div>'%(n,c)
SUB='Đại số 9 · cơ bản A · Buổi 5 · 18:00'
# ---------- GV-05
ST4=['Có mặt','Đi muộn','Vắng có phép','Vắng không phép']
GV05=[('Trần Gia Hân','HS000310','Có mặt',None),('Đỗ Phương Thảo','HS000311','Đi muộn','Vận hành ghi: Đi muộn · Đã nhắc vào lớp'),('Bùi Tuệ Minh','HS000312',None,'Vận hành ghi: Vắng có phép · Xin nghỉ học · PH báo bận'),('Vũ Hải Đăng','HS000313',None,'Vận hành chưa ghi')]
def gv05():
    cards=''
    for n,c,cur,op in GV05:
        cards+=BOX+name(n,c)+pills(ST4,cur)+('<span class="hmt-help" style="margin:0">%s</span>'%op if op else '')+'</div>'
    body='<span class="hmt-help" style="margin:0">Mỗi em một thẻ. Chưa chọn nghĩa là chưa điểm danh. Ô của giáo viên quyết định trạng thái chính thức (R-DD-02).</span>'+cards
    return page(shell('Điểm danh',SUB,CNT(2,4),50,body,FOOT('Lưu','Đã lưu điểm danh. Quay lại các bước của buổi (GV-04).'),'Quay lại các bước của buổi (màn GV-04).'),'GV-05 · Điểm danh (điện thoại)')
def empty(icon,title,txt,btn,toast):
    return '<div class="hmt-box hmt-empty" style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:32px 16px;text-align:center;margin:8px 0"><span style="color:var(--text-secondary)">%s</span><b style="color:var(--text-primary);font-size:15px">%s</b><span class="hmt-help" style="margin:0">%s</span><button class="hmt-btn hmt-btn-primary" type="button" data-toast="%s">%s</button></div>'%(icon,title,txt,toast,btn)
IC_I='<svg class="hmt-ic hmt-ic-lg" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" /> <path d="M12 8v4" /> <path d="M12 16h.01" /></svg>'
IC_L='<svg class="hmt-ic hmt-ic-lg" viewBox="0 0 24 24" aria-hidden="true"><rect width="18" height="11" x="3" y="11" rx="2" ry="2" /> <path d="M7 11V7a5 5 0 0 1 10 0v4" /></svg>'
def sk(n=4):
    return ''.join('<div class="hmt-box" style="padding:12px;display:flex;flex-direction:column;gap:10px"><div style="display:flex;justify-content:space-between"><i class="sk" style="width:140px;height:18px"></i><i class="sk" style="width:70px;height:14px"></i></div><div style="display:flex;gap:6px;flex-wrap:wrap"><i class="sk" style="width:76px;height:40px;border-radius:20px"></i><i class="sk" style="width:76px;height:40px;border-radius:20px"></i><i class="sk" style="width:110px;height:40px;border-radius:20px"></i></div></div>' for _ in range(n))
def gv05_chua_chot():
    body=empty(IC_I,'Buổi chưa chốt danh sách','Chưa có dòng điểm danh nên chưa điểm danh được. Danh sách chốt khi vận hành chốt hoặc hệ thống tự chốt trước giờ học (R-GIO-02, R-GIO-05). Giáo viên không tạo dòng điểm danh (R-GV-08).','Về các bước của buổi','Về các bước của buổi (màn GV-04).')
    return page(shell('Điểm danh','Đại số 8 · cơ bản A · Buổi 1 · 17:00',CNT(0,0).replace('0/0','—'),0,body,'','Quay lại các bước của buổi (màn GV-04).'),'GV-05 · Điểm danh · buổi chưa chốt (điện thoại)')
def gv05_tai():
    return page(shell('Điểm danh',SUB,'<b class="hmt-num" style="font-size:14px">…</b>',0,'<div aria-busy="true" aria-label="Đang tải" style="display:flex;flex-direction:column;gap:10px">'+sk(4)+'</div>','','Quay lại.'),'GV-05 · Điểm danh · đang tải (điện thoại)')
def gv05_quyen():
    body=empty(IC_L,'Bạn không xem được buổi này','Giáo viên và trợ giảng chỉ thấy buổi của lớp mình được phân công (R-GV-08, R-GV-09). Nếu đây là lớp của bạn, hãy liên hệ quản trị viên.','Về trang Hôm nay','Về trang Hôm nay (màn GV-02).')
    return page(shell('Điểm danh','',CNT(0,0).replace('0/0','—'),0,body,'','Quay lại.'),'GV-05 · Điểm danh · không có quyền (điện thoại)')
# ---------- GV-08
ST5=['Đã chấm','Làm chưa xong','Không làm','Nộp sau','Không áp dụng']
GV08=[('Trần Gia Hân','HS000310','Đã chấm','4'),('Đỗ Phương Thảo','HS000311','Làm chưa xong','2'),('Bùi Tuệ Minh','HS000312','Nộp sau',''),('Vũ Hải Đăng','HS000313',None,'')]
SC=['1','2','3','4','5']
def gv08():
    cards=''
    for n,c,cur,sc in GV08:
        need=cur in ('Đã chấm','Làm chưa xong')
        notes={'Nộp sau':'Chờ cập nhật ở buổi sau. Sửa điểm được mà không mở lại buổi cũ (R-GV-11).'}
        nt=notes.get(cur,'')
        cards+=(BOX+name(n,c)+pills(ST5,cur)
          +'<div data-score-row style="%s"><span class="hmt-label" style="margin:0 0 6px;display:block">Điểm (thang 1–5)</span>%s</div>'%('' if need else 'display:none',pills(SC,sc,False,True))
          +'<span class="hmt-help" data-note style="margin:0;%s">%s</span></div>'%('' if nt else 'display:none',nt))
    body='<span class="hmt-help" style="margin:0">BTVN giao ở buổi 4 (13/10), chấm ở buổi này trong hạn hoàn tất của buổi (R-GV-10). Mỗi em một trạng thái. Chưa chọn nghĩa là chưa chấm.</span>'+cards
    return page(shell('Chấm BTVN buổi trước',SUB,CNT(3,4),75,body,FOOT('Lưu','Đã lưu chấm BTVN. Quay lại các bước của buổi (GV-04).'),'Quay lại các bước của buổi (màn GV-04).'),'GV-08 · Chấm BTVN buổi trước (điện thoại)')
def gv08_trong():
    body=empty(IC_I,'Buổi trước không giao BTVN','Không có bài để chấm. Bài giao ở buổi này sẽ được chấm ở buổi kế tiếp (R-GV-10).','Về các bước của buổi','Về các bước của buổi (màn GV-04).')
    return page(shell('Chấm BTVN buổi trước',SUB,CNT(0,0).replace('0/0','—'),0,body,'','Quay lại các bước của buổi (màn GV-04).'),'GV-08 · Chấm BTVN · không có bài (điện thoại)')
def gv08_tai():
    return page(shell('Chấm BTVN buổi trước',SUB,'<b class="hmt-num" style="font-size:14px">…</b>',0,'<div aria-busy="true" aria-label="Đang tải" style="display:flex;flex-direction:column;gap:10px">'+sk(4)+'</div>','','Quay lại.'),'GV-08 · Chấm BTVN · đang tải (điện thoại)')
def gv08_quyen():
    body=empty(IC_L,'Bạn không xem được buổi này','Giáo viên và trợ giảng chỉ thấy buổi của lớp mình được phân công (R-GV-08, R-GV-09). Nếu đây là lớp của bạn, hãy liên hệ quản trị viên.','Về trang Hôm nay','Về trang Hôm nay (màn GV-02).')
    return page(shell('Chấm BTVN buổi trước','',CNT(0,0).replace('0/0','—'),0,body,'','Quay lại.'),'GV-08 · Chấm BTVN · không có quyền (điện thoại)')
FR=[('GV05_dt',gv05),('GV05_chua_chot',gv05_chua_chot),('GV05_tai',gv05_tai),('GV05_quyen',gv05_quyen),('GV08_dt',gv08),('GV08_trong',gv08_trong),('GV08_tai',gv08_tai),('GV08_quyen',gv08_quyen)]
if __name__=='__main__':
    for n,f in FR: open(P+n+'.dc.html','w',encoding='utf-8').write(f())
    print('ok')
