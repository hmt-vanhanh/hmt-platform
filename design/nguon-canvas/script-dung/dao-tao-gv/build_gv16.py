# -*- coding: utf-8 -*-
# GV-16 Giờ dạy của tôi (báo cáo theo tháng, căn cứ tính lương). Dựng từ khuôn KG "báo cáo tháng" (QĐ-Đ24, anh đã duyệt).
# Số mẫu tính từ danh sách buổi nên cộng các dòng luôn bằng tổng (R-GV-14: tính theo ngày buổi diễn ra; buổi huỷ và buổi chưa hoàn tất không tính).
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build_bc as BC   # nạp CSS khuôn báo cáo (.mstep, .stat, .hmt-bar)
import build_gv2 as G
import build_khuon as K
from build_khuon import ic,I,page,phone
from build_gv2 import tag,pcshell,empty,sk,EXTRA_PC,IC_L
from build_bc import count,NEXT,PREV

K.CSS=K.CSS+'.dlgrow{display:flex;flex-direction:column;gap:2px;padding:10px 0;border-bottom:1px solid var(--divider)}.dlgscroll{max-height:460px;overflow:auto}'

C_T7='Toán 7 · nâng cao';C_T6='Toán 6 · cơ bản B';C_D9='Đại số 9 · cơ bản A';C_H9='Hình 9 · cơ bản A';C_T8='Toán 8 · nâng cao'
CHINH,CUNGCO,HOCBU,BOTRO='Học chính','Củng cố','Học bù','Học bổ trợ'
LOAI=[CHINH,CUNGCO,HOCBU,BOTRO]
# (ngày, lớp, buổi, loại, giờ, giờ trễ hoặc 0)
ROWS={
 '10':[('24/10',C_T6,9,CHINH,1.5,0),('21/10',C_D9,4,CHINH,1.5,0),('19/10',C_T7,12,CHINH,1.5,2.0),('18/10',C_T7,11,CUNGCO,1.5,0),('17/10',C_T6,8,CHINH,1.5,0),('17/10',C_H9,4,BOTRO,1.5,0),('17/10',C_D9,3,CHINH,1.5,1.0),
       ('15/10',C_H9,3,CHINH,1.5,0),('14/10',C_D9,2,CHINH,1.5,0),('12/10',C_T7,10,CHINH,1.5,0),('11/10',C_T7,9,CUNGCO,1.5,0),('10/10',C_T6,7,HOCBU,1.5,0),('10/10',C_H9,2,BOTRO,1.5,0),('10/10',C_D9,1,CHINH,1.5,0),
       ('08/10',C_H9,1,CHINH,1.5,0),('05/10',C_T7,8,CHINH,1.5,0),('04/10',C_T7,7,CHINH,1.5,0),('03/10',C_T6,6,CHINH,1.5,0)],
 '09':[('30/09',C_T8,9,CHINH,2.0,0),('28/09',C_T7,6,CUNGCO,1.5,0),('27/09',C_T7,5,CHINH,1.5,0),('26/09',C_T6,5,HOCBU,1.5,0),('25/09',C_T8,8,BOTRO,2.0,0),('22/09',C_T8,7,CHINH,2.0,1.0),('21/09',C_T7,4,CUNGCO,1.5,0),('20/09',C_T7,3,CHINH,1.5,0),
       ('19/09',C_T6,4,CHINH,1.5,0),('18/09',C_T8,6,CHINH,2.0,0),('15/09',C_T8,5,CHINH,2.0,0),('14/09',C_T7,2,CUNGCO,1.5,0),('13/09',C_T7,1,CHINH,1.5,0),('12/09',C_T6,3,CHINH,1.5,0),
       ('11/09',C_T8,4,BOTRO,2.0,0),('08/09',C_T8,3,CHINH,2.0,0),('05/09',C_T6,2,CHINH,1.5,0),('04/09',C_T8,2,CHINH,2.0,0),('01/09',C_T8,1,CHINH,2.0,0)],
 '08':[]}
MONTH={'10':('Tháng 10/2026',('Đang diễn ra, chưa chốt','')),'09':('Tháng 9/2026',('Đã chốt, giữ nguyên','ok')),'08':('Tháng 8/2026',('Đã chốt, giữ nguyên','ok'))}
fm=lambda x:('%.1f'%x).replace('.',',')
def month_data(k):
    rows=ROWS[k];lab,st=MONTH[k]
    tot=sum(r[4] for r in rows);tre=[r for r in rows if r[5]]
    loai=[]
    for l in LOAI:
        rs=[r for r in rows if r[3]==l];g=sum(r[4] for r in rs)
        loai.append([l,len(rs),fm(g),int(round(100*g/tot)) if tot else 0])
    assert sum(x[1] for x in loai)==len(rows) and abs(sum(float(x[2].replace(',','.')) for x in loai)-tot)<1e-9
    return dict(lab=lab,st=list(st),buoi=len(rows),gio=fm(tot),tre=len(tre),giotre=fm(sum(r[5] for r in tre)),loai=loai,
                rows=[[r[0],'%s · Buổi %d'%(r[1],r[2]),r[3],fm(r[4]),('Trễ hạn · %s giờ'%fm(r[5])) if r[5] else 'Đúng hạn',1 if r[5] else 0] for r in rows])
DATA={k:month_data(k) for k in ROWS}
# chốt số mẫu: tổng trên thẻ = cộng các dòng
assert DATA['10']['buoi']==18 and DATA['10']['gio']=='27,0' and DATA['10']['tre']==2 and DATA['10']['giotre']=='3,0'
assert DATA['09']['buoi']==19 and DATA['09']['gio']=='33,0' and DATA['09']['tre']==1 and DATA['09']['giotre']=='1,0'

JS=r"""
    const DATA = __DATA__;
    const pc = root.classList.contains('k14');
    let cur = '__CUR__';
    const ORDER = ['08', '09', '10'];
    const set = (sel, v) => { root.querySelectorAll(sel).forEach(e => { e.textContent = v; }); };
    const render = () => { const d = DATA[cur];
      set('[data-month-label]', d.lab);
      root.querySelectorAll('[data-mstat]').forEach(st => { st.textContent = d.st[0]; st.className = 'hmt-tag ' + (d.st[1] ? 'hmt-tag-success' : ''); });
      set('[data-v=buoi]', d.buoi); set('[data-v=gio]', d.gio); set('[data-v=tre]', d.tre); set('[data-v=giotre]', d.giotre);
      const has = d.buoi > 0;
      const show = (e, on) => { if (e.dataset.d0 === undefined) e.dataset.d0 = e.style.display; e.style.display = on ? e.dataset.d0 : 'none'; };
      root.querySelectorAll('[data-has]').forEach(e => show(e, has));
      root.querySelectorAll('[data-none]').forEach(e => show(e, !has));
      const lo = root.querySelector('[data-loailist]');
      if (lo) lo.innerHTML = d.loai.map(l => '<div class="hmt-box" data-loai style="padding:12px;' + (pc ? 'display:flex;align-items:center;gap:12px;border:0;padding:6px 0' : '') + '"><span style="' + (pc ? 'width:110px;flex:0 0 110px;font-size:13px' : 'display:block') + '"><b style="font-size:' + (pc ? 13 : 15) + 'px">' + l[0] + '</b></span>' + (pc ? '' : '<span class="hmt-help" style="display:block;margin:2px 0 6px">' + l[1] + ' buổi · ' + l[2] + ' giờ</span>') + '<span style="display:flex;flex:1"><span class="hmt-bar"><i style="width:' + l[3] + '%"></i></span></span>' + (pc ? '<span class="hmt-help" style="width:130px;text-align:right;margin:0">' + l[1] + ' buổi · ' + l[2] + ' giờ</span>' : '') + '</div>').join('');
      const tl = root.querySelector('[data-latelist]');
      if (tl) { const late = d.rows.filter(r => r[5]); tl.innerHTML = late.length ? late.map(r => '<tr><td>' + r[0] + '</td><td>' + r[1] + '</td><td>' + r[2] + '</td><td>' + r[3] + '</td><td><span class="hmt-tag hmt-tag-danger">' + r[4] + '</span></td></tr>').join('') : '<tr><td colspan="5" class="hmt-help">Không có buổi trễ hạn.</td></tr>'; }
      const dl = root.querySelector('[data-detail]');
      if (dl) { dl.innerHTML = pc
        ? '<table class="hmt-table wrapt" style="width:100%"><thead><tr><th>Ngày</th><th>Lớp</th><th>Loại</th><th>Giờ</th><th>Thời hạn</th></tr></thead><tbody>' + d.rows.map(r => '<tr><td>' + r[0] + '</td><td>' + r[1] + '</td><td>' + r[2] + '</td><td>' + r[3] + '</td><td><span class="hmt-tag ' + (r[5] ? 'hmt-tag-danger' : 'hmt-tag-success') + '">' + r[4] + '</span></td></tr>').join('') + '</tbody></table>'
        : d.rows.map(r => '<div class="dlgrow"><div style="display:flex;justify-content:space-between;gap:8px"><b style="font-size:14px">' + r[1] + '</b><span class="hmt-tag ' + (r[5] ? 'hmt-tag-danger' : 'hmt-tag-success') + '">' + r[4] + '</span></div><span class="hmt-help" style="margin:0">' + r[0] + ' · ' + r[2] + ' · ' + r[3] + ' giờ</span></div>').join(''); }
      set('[data-dsum]', 'Cộng: ' + d.buoi + ' buổi · ' + d.gio + ' giờ · ' + d.tre + ' buổi trễ hạn (' + d.giotre + ' giờ trễ)');
      set('[data-dtitle]', 'Buổi trong ' + d.lab.toLowerCase());
      set('[data-mnote]', d.st[1] ? 'Tháng đã chốt giữ nguyên, không đổi dù sửa buổi sau đó (R-GV-14).' : 'Tháng chưa chốt: số liệu cập nhật khi buổi hoàn tất (R-GV-14).');
      root.querySelectorAll('[data-prev]').forEach(b => { b.disabled = cur === ORDER[0]; });
      root.querySelectorAll('[data-next]').forEach(b => { b.disabled = cur === ORDER[ORDER.length - 1]; }); };
    root.addEventListener('click', ev => {
      if (ev.target.closest('[data-prev]')) { const i = ORDER.indexOf(cur); if (i > 0) { cur = ORDER[i - 1]; render(); } }
      else if (ev.target.closest('[data-next]')) { const i = ORDER.indexOf(cur); if (i < ORDER.length - 1) { cur = ORDER[i + 1]; render(); } }
      else if (ev.target.closest('[data-retry]')) { const b = ev.target.closest('[data-retry]'); b.disabled = true; const o = b.textContent; b.textContent = 'Đang thử lại…'; setTimeout(() => { b.disabled = false; b.textContent = o; toast('Vẫn chưa kết nối được. Kiểm tra mạng rồi thử lại.'); }, 900); }
    });
    render();
"""
def extra(cur): return EXTRA_PC+JS.replace('__DATA__',json.dumps(DATA,ensure_ascii=False)).replace('__CUR__',cur)

X=ic('<path d="M18 6 6 18"/><path d="m6 6 12 12"/>')
NOTE='Tính theo ngày buổi diễn ra (R-GV-14). Buổi huỷ không tính. Buổi chưa hoàn tất chưa được tính giờ, xem ở Cần làm.'
def stepper():
    return ('<div class="hmt-box" style="padding:10px 12px"><div class="mstep"><button class="hmt-iconbtn" type="button" data-prev="1" aria-label="Tháng trước">%s</button><div style="text-align:center"><b style="font-size:16px" data-month-label></b><div style="margin-top:2px"><span class="hmt-tag" data-mstat></span></div></div><button class="hmt-iconbtn" type="button" data-next="1" aria-label="Tháng sau">%s</button></div></div>')%(PREV,NEXT)
def detail_dlg(w,table_h=''):
    return ('<div class="hmt-scrim" data-dlg="ct" style="position:absolute;inset:0;z-index:50;align-items:center;justify-content:center;padding:0;display:none"><div class="hmt-dialog" role="dialog" aria-label="Danh sách buổi trong tháng" style="width:%dpx;flex:0 0 %dpx;max-width:calc(100%% - 24px)">'
            '<div class="hmt-dialog-h"><h2 data-dtitle>Buổi trong tháng</h2><button class="hmt-iconbtn x" type="button" aria-label="Đóng" data-close="1">%s</button></div>'
            '<div class="hmt-dialog-b"><div class="dlgscroll" data-detail style="%s"></div><p class="hmt-help" style="margin:10px 0 0"><b data-dsum></b><br>%s</p></div>'
            '<div class="hmt-dialog-f"><button class="hmt-btn hmt-btn-primary" type="button" data-close="1">Đóng</button></div></div></div>')%(w,w,X,table_h,NOTE)

def phone_main(cur='10',title='GV-16 · Giờ dạy của tôi (điện thoại)'):
    stat='<div class="stat">'+count('Số buổi','','buoi',True)+count('Tổng giờ','','gio')+count('Buổi trễ hạn','','tre',False,True)+count('Giờ trễ','','giotre',False,True)+'</div>'
    has=('<div data-has style="display:flex;flex-direction:column;gap:10px"><b style="font-size:13px;color:var(--text-secondary)">GIỜ THEO LOẠI BUỔI</b><div data-loailist style="display:flex;flex-direction:column;gap:8px"></div>'
         '<button class="hmt-btn hmt-btn-lg" type="button" data-open="ct" style="min-height:48px">Xem chi tiết</button></div>')
    none=empty(IC_L.replace('rect width="18" height="11" x="3" y="11" rx="2" ry="2" /><path d="M7 11V7a5 5 0 0 1 10 0v4" />','rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>'),'Tháng này chưa có buổi dạy','Tháng không có buổi nào đã hoàn tất thì không có giờ để tính. Chọn tháng khác bằng mũi tên.','Về tháng này','x').replace('class="hmt-box hmt-empty"','data-none class="hmt-box hmt-empty"',1).replace('<button class="hmt-btn hmt-btn-primary" type="button" data-toast="x">Về tháng này</button>','')
    body=stepper()+stat+has+none+'<span class="hmt-help" style="margin:0 2px"><span data-mnote></span> '+NOTE+'</span>'
    h=phone('kg','Giờ dạy của tôi','Căn cứ tính lương',body,back=True)
    from build_gv2 import with_dlg
    return page('kg',title,390,844,with_dlg(h,detail_dlg(340)),extra(cur))
def phone_state(kind):
    if kind=='tai':
        body='<div class="hmt-box" style="padding:12px;display:flex;flex-direction:column;gap:8px"><i class="sk" style="width:50%;height:16px"></i><i class="sk" style="width:35%;height:12px"></i></div><div class="stat">'+''.join('<div class="hmt-box" style="padding:12px;display:flex;flex-direction:column;gap:8px"><i class="sk" style="width:55%;height:12px"></i><i class="sk" style="width:40%;height:22px"></i></div>' for _ in range(4))+'</div>'+sk(3,72)
        t='đang tải'
    elif kind=='loi':
        body=('<div class="hmt-alert hmt-alert-danger" role="alert">'+ic('<circle cx="12" cy="12" r="10" /><path d="M12 8v4" /><path d="M12 16h.01" />')+'<span><b>Không tải được giờ dạy.</b> Kiểm tra kết nối mạng rồi thử lại. Số liệu cũ không bị mất.</span></div>'
              '<button class="hmt-btn hmt-btn-primary hmt-btn-lg" type="button" data-retry="1" style="min-height:48px">Thử lại</button>')
        t='lỗi mạng'
    else:
        body=empty(IC_L,'Bạn không xem được mục này','Giờ dạy chỉ hiện cho chính giáo viên. Nếu tài khoản chưa liên kết hồ sơ giáo viên, hãy liên hệ quản trị viên (R-GV-08, R-GV-14).','Về trang Hôm nay','Về trang Hôm nay (màn GV-02).')
        t='không có quyền'
    h=phone('kg','Giờ dạy của tôi','' if kind=='quyen' else 'Căn cứ tính lương',body,back=True)
    return page('kg','GV-16 · Giờ dạy của tôi · %s (điện thoại)'%t,390,844,h,extra('10') if kind=='loi' else EXTRA_PC)
def pc_main(cur='10',title='GV-16 · Giờ dạy của tôi (laptop)'):
    sel=('<div class="hmt-field" style="min-width:300px"><label>Tháng</label><span style="display:flex;gap:6px;align-items:center"><button class="hmt-iconbtn" type="button" data-prev="1" aria-label="Tháng trước">%s</button><b data-month-label style="min-width:110px;text-align:center"></b><button class="hmt-iconbtn" type="button" data-next="1" aria-label="Tháng sau">%s</button><span class="hmt-tag" data-mstat></span></span></div>')%(PREV,NEXT)
    filt=('<div style="display:flex;gap:12px;align-items:flex-end;padding:12px 16px;background:var(--bg-surface);border:1px solid var(--divider);border-radius:var(--radius-lg,12px)">'+sel+'<span class="hmt-help" style="margin:0;flex:1" data-mnote></span><button class="hmt-btn hmt-btn-primary" type="button" data-open="ct" data-has>Xem chi tiết</button></div>')
    cards='<div style="display:flex;gap:12px">'+''.join(count(t,'',k,hl,w).replace('min-width:0','flex:1;min-width:0') for t,k,hl,w in [('Số buổi','buoi',True,False),('Tổng giờ','gio',False,False),('Buổi trễ hạn','tre',False,True),('Giờ trễ','giotre',False,True)])+'</div>'
    p1=('<section class="hmt-panel" data-has style="flex:1;min-width:0"><div class="hmt-panel-h">Giờ theo loại buổi</div><div class="hmt-panel-b" style="gap:6px"><div data-loailist style="display:flex;flex-direction:column;gap:4px"></div><span class="hmt-help">Giờ dạy tính cho người dạy thật, buổi đã Done, gồm cả học bổ trợ.</span></div></section>')
    p2=('<section class="hmt-panel" data-has style="flex:1.3;min-width:0"><div class="hmt-panel-h">Buổi trễ hạn trong tháng</div><div class="hmt-table-wrap"><table class="hmt-table wrapt" style="width:100%"><thead><tr><th>Ngày</th><th>Lớp</th><th>Loại</th><th>Giờ</th><th>Thời hạn</th></tr></thead><tbody data-latelist></tbody></table></div></section>')
    none=empty(IC_L.replace('rect width="18" height="11" x="3" y="11" rx="2" ry="2" /><path d="M7 11V7a5 5 0 0 1 10 0v4" />','rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>'),'Tháng này chưa có buổi dạy','Tháng không có buổi nào đã hoàn tất thì không có giờ để tính. Chọn tháng khác bằng mũi tên.','Về tháng này','x').replace('class="hmt-box hmt-empty"','data-none class="hmt-box hmt-empty"',1).replace('<button class="hmt-btn hmt-btn-primary" type="button" data-toast="x">Về tháng này</button>','')
    content='<div style="display:flex;flex-direction:column;gap:12px">'+filt+cards+'<div data-has style="display:flex;gap:12px;align-items:stretch">'+p2+p1+'</div>'+none+'<span class="hmt-help" style="margin:0">'+NOTE+'</span></div>'
    h=pcshell('Tài khoản','Tài khoản','Giờ dạy của tôi',content,dlg=detail_dlg(820)).replace('class="kg"','class="k14"',1)
    return page('k14',title,1440,900,h,extra(cur))
def build():
    F={}
    F['GV16_dt']=phone_main('10');F['GV16_pc']=pc_main('10')
    F['GV16_da_chot_dt']=phone_main('09','GV-16 · Giờ dạy của tôi · tháng đã chốt (điện thoại)');F['GV16_da_chot_pc']=pc_main('09','GV-16 · Giờ dạy của tôi · tháng đã chốt (laptop)')
    F['GV16_trong']=phone_main('08','GV-16 · Giờ dạy của tôi · tháng chưa có buổi (điện thoại)')
    F['GV16_tai']=phone_state('tai');F['GV16_loi']=phone_state('loi');F['GV16_quyen']=phone_state('quyen')
    return F
if __name__=='__main__':
    for k,v in build().items(): open(K.OUT+k+'.dc.html','w',encoding='utf-8').write(v)
    print('ok',len(build()))
