# -*- coding: utf-8 -*-
# BUOI-03 Điểm danh vận hành: dựng trạng thái từ khuôn K12 (máy tính, điện thoại)
import sys,re; sys.path.insert(0,'scripts')
P='nv/project/'
pc=open(P+'K12_pc.dc.html',encoding='utf-8').read()
mb=open(P+'K12.dc.html',encoding='utf-8').read()
REAS=['Không nghe máy','Đã nhắc vào lớp','Đã vào lớp','Xin nghỉ học','Khác']
ST=['Có mặt','Đi muộn','Vắng có phép','Vắng không phép']
def gv(cur):
    if cur: return '<span class="hmt-tag hmt-tag-success">%s</span>'%cur if cur=='Có mặt' else '<span class="hmt-tag hmt-tag-warning">%s</span>'%cur
    return '<span class="hmt-help" style="margin:0">Chưa điểm danh</span>'
def sel(cur,w,dis=False):
    o='<option value="">Chọn lý do…</option>'+''.join('<option%s>%s</option>'%(' selected' if x==cur else '',x) for x in REAS)
    return '<select class="hmt-input hmt-select" aria-label="Lý do liên hệ" style="%s"%s>%s</select>'%(w,' disabled' if dis else '',o)
def pills(cur,dis=False,style=''):
    return '<div class="hmt-pills" role="group" aria-label="Trạng thái vận hành" style="flex-wrap:wrap;gap:6px">'+''.join('<button type="button" aria-pressed="%s" style="%s"%s>%s</button>'%('true' if x==cur else 'false',style,' disabled' if dis else '',x) for x in ST)+'</div>'
CRUMB=lambda b:'<a href="#">Đào tạo</a>{sv}<a href="#">Buổi học</a>{sv}<a href="#">%s</a>{sv}<span aria-current="page">Điểm danh vận hành</span>'%b
SV=re.search(r'<svg.*?</svg>',pc[pc.find('<nav class="hmt-crumb"'):],re.S).group(0)
def crumb(pg,b):
    i=pg.find('<nav class="hmt-crumb"'); j=pg.find('</nav>',i)
    return pg[:i]+'<nav class="hmt-crumb" aria-label="Đường dẫn">'+CRUMB(b).replace('{sv}',SV)+pg[j:]
def set_h1(pg,t):
    return re.sub(r'<h1>.*?</h1>','<h1>%s</h1>'%t,pg,count=1)
TOASTJS="      const tb = ev.target.closest('[data-toast]'); if (tb) { let t = root.querySelector('.ix-toast'); if (!t) { t = document.createElement('div'); t.className = 'ix-toast'; root.appendChild(t); } t.textContent = tb.getAttribute('data-toast'); t.classList.add('on'); setTimeout(() => t.classList.remove('on'), 2400); return; }\n      const b = ev.target.closest('[data-save]');"
def content(pg,inner):
    i=pg.find('<div class="hmt-content"'); tail=pg[pg.find('\n</x-dc>'):]
    out=pg[:i]+inner+'</div></div>'+tail
    return out.replace("      const b = ev.target.closest('[data-save]');",TOASTJS,1)
STU_N=[('Trần Gia Hân','GD000310','Có mặt','','Có mặt'),('Đỗ Phương Thảo','GD000311','Đi muộn','Đã nhắc vào lớp',None),('Bùi Tuệ Minh','GD000312','Vắng có phép','Xin nghỉ học',None),('Vũ Hải Đăng','GD000313',None,'',None)]
STU_D=[('Phạm Gia Huy','GD000340','Có mặt','','Có mặt'),('Ngô Thùy Dương','GD000341','Có mặt','','Có mặt'),('Đặng Quốc Anh','GD000342','Đi muộn','Đã nhắc vào lớp','Đi muộn'),('Lưu Bảo Châu','GD000343','Vắng có phép','Xin nghỉ học','Vắng có phép')]
def table(rows,dis=False):
    t='<div class="hmt-table-wrap"><table class="hmt-table"><thead><tr><th>Học sinh</th><th>Vận hành</th><th>Giáo viên (chính thức)</th><th>Lý do liên hệ</th><th>Ghi chú</th></tr></thead><tbody>'
    for n,g,op,rs,go in rows:
        t+='<tr><td><b>%s</b><div class="hmt-help" style="margin:0">%s</div></td><td>%s</td><td>%s</td><td>%s</td><td><input class="hmt-input" style="width:100%%" value="" placeholder="%s" aria-label="Ghi chú"%s></td></tr>'%(n,g,pills(op,dis),gv(go),sel(rs,'width:180px',dis),'—' if dis else 'Không bắt buộc',' disabled' if dis else '')
    return t+'</tbody></table></div>'
def al(kind,txt):
    return '<div class="hmt-alert hmt-alert-%s" role="alert" style="margin:12px 16px">%s<span>%s</span></div>'%(kind,'<svg class="hmt-ic " viewBox="0 0 24 24" aria-hidden="true"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3" /> <path d="M12 9v4" /> <path d="M12 17h.01" /></svg>',txt)
def head(prog,right):
    return '<div style="padding:12px 16px;display:flex;align-items:center;gap:16px;border-bottom:1px solid var(--divider)">%s<div style="margin-left:auto;display:flex;gap:8px">%s</div></div>'%(prog,right)
PROG=lambda a,b:'<b>Đã ghi %d/%d em</b><div style="flex:1;max-width:320px;height:6px;background:var(--bg-subtle);border-radius:3px"><div style="width:%d%%;height:100%%;background:var(--brand-500);border-radius:3px"></div></div>'%(a,b,100*a//b)
FOOT='<div class="hmt-help" style="padding:10px 16px;margin:0">Cột Giáo viên (chính thức) chỉ đọc: ô của giáo viên quyết định trạng thái chính thức (R-DD-02). Lý do liên hệ ghi được cho mọi trạng thái (R-DD-03). Em chưa chọn nghĩa là chưa làm.</div>'
def pcpage(b,h1,inner,tag=''):
    pg=crumb(pc,b); pg=set_h1(pg,h1); pg=pg.replace('<title>K12 · Tác vụ từng bước (máy tính)</title>','<title>BUOI-03 · Điểm danh vận hành</title>')
    return content(pg,inner)
B1='Đại số 9 · cơ bản A · Buổi 5 · 20/10'; H1='Điểm danh vận hành · '+B1
def f_nhap():
    inner='<div class="hmt-content" style="min-height:0;overflow:auto"><div class="hmt-box" style="margin:0">'+head(PROG(3,4),'<button class="hmt-btn hmt-btn-primary" type="button" data-save="1">Lưu</button>')+table(STU_N)+FOOT+'</div></div>'
    return pcpage(B1,H1,inner)
B2='Toán 6 · cơ bản B · Buổi 9 · 20/10'
def f_done():
    inner='<div class="hmt-content" style="min-height:0;overflow:auto"><div class="hmt-box" style="margin:0">'+head(PROG(4,4),'<span class="hmt-tag hmt-tag-success">Done</span>')+al('info','Buổi đã Done, đã trừ giờ: điểm danh vận hành chỉ còn xem. Sai thì Trưởng cơ sở sửa kèm lý do ở bản ghi buổi (BUOI-14, R-GIO-07).')+table(STU_D,True)+FOOT+'</div></div>'
    return pcpage(B2,'Điểm danh vận hành · '+B2,inner)
B3='Đại số 8 · cơ bản A · Buổi 1 · 20/10'
def f_nhapchua():
    inner=('<div class="hmt-content" style="min-height:0;overflow:auto"><div class="hmt-box hmt-empty" style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:48px 20px;text-align:center;min-height:360px;margin:var(--space-6) auto;max-width:600px"><span style="color:var(--text-secondary)"><svg class="hmt-ic hmt-ic-lg" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" /> <path d="M12 8v4" /> <path d="M12 16h.01" /></svg></span><b style="color:var(--text-primary);font-size:16px;font-family:var(--font-heading)">Buổi chưa chốt danh sách</b><span class="hmt-help" style="max-width:480px">Buổi đang ở Nháp nên chưa có dòng điểm danh. Dòng điểm danh sinh khi buổi chuyển sang Đã chốt; hệ thống tự chốt lúc 16:30, tức 30 phút trước giờ bắt đầu (R-GIO-02, R-GIO-05). Bấm Chốt danh sách ở bản ghi buổi để chốt ngay.</span><button class="hmt-btn hmt-btn-primary" type="button" data-toast="Về bản ghi buổi (màn BUOI-02).">Về bản ghi buổi</button></div></div>')
    return pcpage(B3,'Điểm danh vận hành · '+B3,inner)
def f_tai():
    sk='<i class="sk" style="height:%dpx;width:%s"></i>'
    rows=''.join('<div style="display:flex;gap:16px;align-items:center;padding:12px 16px;border-top:1px solid var(--bg-subtle)"><i class="sk" style="width:150px;height:28px"></i><i class="sk" style="width:380px;height:28px"></i><i class="sk" style="width:90px;height:20px"></i><i class="sk" style="width:180px;height:32px"></i><i class="sk" style="width:200px;height:32px"></i></div>' for _ in range(4))
    inner='<div class="hmt-content" aria-busy="true" aria-label="Đang tải" style="min-height:0;overflow:auto"><div class="hmt-box" style="margin:0"><div style="padding:12px 16px;display:flex;gap:16px"><i class="sk" style="width:110px;height:20px"></i><i class="sk" style="width:260px;height:6px;margin-top:7px"></i></div>'+rows+'</div></div>'
    pg=pcpage(B1,H1,inner)
    return pg.replace('</style>','.sk{display:block;border-radius:6px;background:linear-gradient(90deg,var(--bg-subtle) 25%,var(--divider) 37%,var(--bg-subtle) 63%);background-size:400% 100%;animation:skm 1.4s ease infinite}@keyframes skm{0%{background-position:100% 50%}100%{background-position:0 50%}}</style>',1)
def f_quyen():
    inner=('<div class="hmt-content" style="min-height:0;overflow:auto"><div class="hmt-box hmt-empty" style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:48px 20px;text-align:center;min-height:420px;margin:var(--space-6) auto;max-width:560px"><span style="color:var(--text-secondary)"><svg class="hmt-ic hmt-ic-lg" viewBox="0 0 24 24" aria-hidden="true"><rect width="18" height="11" x="3" y="11" rx="2" ry="2" /> <path d="M7 11V7a5 5 0 0 1 10 0v4" /></svg></span><b style="color:var(--text-primary);font-size:16px;font-family:var(--font-heading)">Bạn không có quyền ghi điểm danh vận hành</b><span class="hmt-help" style="max-width:420px">Chỉ CSKH và Admin ghi điểm danh phía vận hành. Giáo viên điểm danh ở cổng giáo viên (R-DD-02). Nếu cần, hãy liên hệ quản trị viên của trung tâm.</span><button class="hmt-btn hmt-btn-primary" type="button" data-toast="Về trang chủ.">Về trang chủ</button></div></div>')
    return pcpage(B1,H1,inner)
def f_dt():
    s=mb
    s=s.replace('<title>K12 · Tác vụ từng bước (điện thoại)</title>','<title>BUOI-03 · Điểm danh vận hành (điện thoại)</title>')
    cards=''
    for n,g,op,rs,go in STU_N:
        cards+=('<div class="hmt-box" style="padding:12px;display:flex;flex-direction:column;gap:10px"><div style="display:flex;justify-content:space-between;align-items:baseline"><b style="font-size:15px">%s</b><span class="hmt-help" style="margin:0">%s</span></div>'%(n,g)
          +pills(op,False,'min-height:40px;padding:0 12px')
          +'<div style="display:flex;justify-content:space-between;align-items:center"><span class="hmt-label" style="margin:0">Giáo viên (chính thức)</span>%s</div>'%gv(go)
          +'<label class="hmt-field" style="margin:0"><span class="hmt-label">Lý do liên hệ</span>%s</label><label class="hmt-field" style="margin:0"><span class="hmt-label">Ghi chú</span><input class="hmt-input" style="width:100%%;min-height:40px" placeholder="Không bắt buộc"></label></div>'%sel(rs,'width:100%;min-height:40px'))
    i=s.find('<div class="hmt-box"'); j=s.find('</div></div><div style="padding:10px 12px 14px')
    s=s[:i]+cards+s[j+6:]
    s=s.replace('<b class="hmt-num" style="font-size:14px">3/8</b>','<b class="hmt-num" style="font-size:14px">3/4</b>').replace('width:37.5%','width:75%')
    return s
FR=[('BUOI03_nhap',f_nhap),('BUOI03_done',f_done),('BUOI03_chua_chot',f_nhapchua),('BUOI03_tai',f_tai),('BUOI03_quyen',f_quyen),('BUOI03_dt',f_dt)]
if __name__=='__main__':
    for n,f in FR: open(P+n+'.dc.html','w',encoding='utf-8').write(f())
    print('ok')
