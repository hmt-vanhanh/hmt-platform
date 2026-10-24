# -*- coding: utf-8 -*-
# Đợt 3 cổng Giáo viên: GV-05 điểm danh, GV-06 nội dung + BTVN giao, GV-07 chấm nhận xét, GV-08 chấm BTVN buổi trước.
# Dựng từ bộ khuôn KG đã duyệt (K12 điện thoại, K14 laptop), không tạo khuôn mới.
import sys,os,re,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build_gv2 as G
import build_khuon as K
from build_khuon import ic,I,page,phone
from build_gv2 import tag,empty,sk,pcshell,with_dlg,EXTRA_PC,IC_I,IC_L,IC_C,SUB1

K.CSS=K.CSS+('.att{display:grid;grid-template-columns:1fr 1fr;gap:6px}'
 '.att button,.seg button{min-height:44px;border:1px solid var(--border-default,#D9D2C7);border-radius:8px;background:var(--bg-surface);font:inherit;font-size:14px;cursor:pointer;color:inherit;padding:0 8px}'
 '.att button:disabled,.seg button:disabled{opacity:.5;cursor:not-allowed}'
 '.att button[aria-pressed=true][data-s=ok]{background:#EAF5EA;border-color:var(--success-600,#2E7D32);font-weight:600}'
 '.att button[aria-pressed=true][data-s=late]{background:#FFF4D6;border-color:var(--warning-600,#B26A00);font-weight:600}'
 '.att button[aria-pressed=true][data-s=abs]{background:var(--danger-600,#C62828);border-color:var(--danger-600,#C62828);color:#fff;font-weight:600}'
 '.seg{display:grid;grid-template-columns:1fr 1fr;gap:6px}.seg button[aria-pressed=true]{background:var(--brand-500);border-color:var(--brand-500);color:#fff;font-weight:600}'
 '.seg.row{display:flex;gap:4px}.seg.row button{min-height:36px;font-size:12.5px;padding:0 8px;white-space:nowrap}'
 '.att.row{display:flex;gap:4px}.att.row button{min-height:36px;font-size:12.5px;padding:0 10px;white-space:nowrap}'
 '.ta{width:100%;box-sizing:border-box;min-height:72px;padding:8px 10px;font:inherit;font-size:14px;border:1px solid var(--border-default,#D9D2C7);border-radius:8px;background:var(--bg-surface);resize:vertical}'
 '.ln{display:flex;gap:6px;align-items:center}.ln input{flex:1;min-width:0;min-height:44px;padding:0 10px;font:inherit;font-size:14px;border:1px solid var(--border-default,#D9D2C7);border-radius:8px;background:var(--bg-surface)}')

SUB='Đại số 9 · cơ bản A · Buổi 5 · 24/10 18:00–19:30'
X=ic('<path d="M18 6 6 18"/><path d="m6 6 12 12"/>')
PLUS=ic('<path d="M12 5v14M5 12h14"/>')
TRASH=ic('<path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M19 6l-1 14H6L5 6"/>')
LV=['Rất yếu','Yếu','Trung bình','Khá','Tốt']

# ---------- hộp thoại rời màn khi chưa lưu (QĐ-Đ18)
def roi(w):
    return ('<div class="hmt-scrim" data-dlg="roi" style="position:absolute;inset:0;z-index:50;align-items:center;justify-content:center;padding:0;display:none"><div class="hmt-dialog" role="dialog" aria-label="Chưa lưu thay đổi" style="width:%dpx;flex:0 0 %dpx;max-width:calc(100%% - 24px)">'
     '<div class="hmt-dialog-h"><h2>Chưa lưu thay đổi</h2><button class="hmt-iconbtn x" type="button" aria-label="Đóng" data-close="1">%s</button></div>'
     '<div class="hmt-dialog-b"><p style="margin:0;font-size:14px;line-height:1.55">Bạn đã sửa nhưng chưa bấm Lưu. Rời màn bây giờ thì các thay đổi này mất.</p></div>'
     '<div class="hmt-dialog-f"><button class="hmt-btn" type="button" data-leave-ok="1">Rời đi, bỏ thay đổi</button><button class="hmt-btn hmt-btn-primary" type="button" data-close="1">Ở lại để lưu</button></div></div></div>')%(w,w,X)

def vang_dlg(w):
    return ('<div class="hmt-scrim" data-dlg="vang" style="position:absolute;inset:0;z-index:50;align-items:center;justify-content:center;padding:0;display:none"><div class="hmt-dialog" role="dialog" aria-label="Đổi sang Vắng" style="width:%dpx;flex:0 0 %dpx;max-width:calc(100%% - 24px)">'
     '<div class="hmt-dialog-h"><h2>Đổi sang Vắng?</h2><button class="hmt-iconbtn x" type="button" aria-label="Đóng" data-close="1">%s</button></div>'
     '<div class="hmt-dialog-b"><p style="margin:0 0 6px;font-size:14px"><b data-vname>Em này</b></p><p style="margin:0;font-size:14px;line-height:1.55">Điểm đã nhập của em này sẽ không được tính. Đổi lại Có mặt thì hiện lại.</p></div>'
     '<div class="hmt-dialog-f"><button class="hmt-btn" type="button" data-vang-ok="1">Đổi sang Vắng</button><button class="hmt-btn hmt-btn-primary" type="button" data-close="1">Giữ nguyên</button></div></div></div>')%(w,w,X)
# ---------- hai người cùng sửa một ô (Đ39, R-GV-09): hộp thoại hai nút, hiện lúc bấm Lưu
CF_WHO='Lê Thu Hà'
def cf_dlg(w,who=CF_WHO):
    return ('<div class="hmt-scrim" data-dlg="cf" style="position:absolute;inset:0;z-index:55;align-items:center;justify-content:center;padding:0;display:none"><div class="hmt-dialog" role="dialog" aria-modal="true" aria-label="Có ô vừa được %s sửa" style="width:%dpx;flex:0 0 %dpx;max-width:calc(100%% - 24px)">'
     '<div class="hmt-dialog-h"><h2>Có ô vừa được %s sửa</h2></div>'
     '<div class="hmt-dialog-b"><p style="margin:0 0 4px;font-size:14px;line-height:1.55">Từ lúc bạn mở màn, %s đã sửa các ô dưới đây. Chọn bên nào sẽ được ghi.</p><ul data-cf-list style="margin:0;padding:0;list-style:none"></ul></div>'
     '<div class="hmt-dialog-f"><button class="hmt-btn" type="button" data-cf-mine="1">Giữ của tôi</button><button class="hmt-btn hmt-btn-primary" type="button" data-cf-theirs="1">Lấy của %s</button></div></div></div>')%(who,w,w,who,who,who)
EXTRA_CF = r"""
    // Hai người cùng sửa một ô (Đ39, R-GV-09): chỉ hỏi lúc bấm Lưu; không chặn lúc nhập, không cảnh báo tại ô.
    // Bấm ra ngoài hoặc Esc: quay lại màn, không lưu, giữ nguyên. Không có nút Đóng.
    const CF = __CFG__;
    root.querySelectorAll('input[data-val]').forEach(i => { i.value = i.getAttribute('data-val'); });
    const cfScrim = root.querySelector('[data-dlg="cf"]');
    const cfNorm = s => (s || '').trim().replace(/^\d\s+/, '');
    const cfEl = c => root.querySelectorAll(c.sel)[c.i || 0];
    const cfGet = el => { if (!el) return ''; if (el.matches('input,textarea')) return el.value.trim(); const p = el.querySelector('[aria-pressed=true]'); return p ? cfNorm(p.textContent) : ''; };
    const cfSet = (el, v) => { if (!el) return; if (el.matches('input,textarea')) { el.value = v; return; } const b = Array.from(el.querySelectorAll('button')).find(x => cfNorm(x.textContent) === v); if (b) b.click(); };
    // ô vênh: người khác đã sửa (theirs khác loaded), mình cũng đã sửa (mine khác loaded) và hai bên khác nhau
    const cfConf = () => CF.cells.map(c => ({ c: c, el: cfEl(c), mine: cfGet(cfEl(c)) })).filter(x => x.c.theirs !== x.c.loaded && x.mine !== x.c.loaded && x.mine !== x.c.theirs);
    let cfBtn = null, cfOK = false;
    const cfLine = (t, v) => { const d = document.createElement('div'); d.style.cssText = 'font-size:13.5px;line-height:1.5'; d.appendChild(document.createTextNode(t + ': ')); const b = document.createElement('b'); b.textContent = v || '(trống)'; d.appendChild(b); return d; };
    const cfShow = list => { const ul = cfScrim.querySelector('[data-cf-list]'); ul.innerHTML = '';
      list.forEach(x => { const li = document.createElement('li'); li.style.cssText = 'padding:10px 0;border-bottom:1px solid var(--divider)'; const h = document.createElement('b'); h.style.fontSize = '14px'; h.textContent = x.c.name; li.appendChild(h); const s = document.createElement('div'); s.className = 'hmt-help'; s.style.margin = '2px 0 4px'; s.textContent = x.c.crit; li.appendChild(s); li.appendChild(cfLine('Của bạn', x.mine)); li.appendChild(cfLine('Của ' + CF.who, x.c.theirs)); ul.appendChild(li); });
      cfScrim.style.display = 'flex'; const f = cfScrim.querySelector('[data-cf-theirs]'); if (f) f.focus(); };
    const cfClose = () => { cfScrim.style.display = 'none'; };
    const cfFinish = apply => { const l = cfConf(); if (apply) l.forEach(x => cfSet(x.el, x.c.theirs)); CF.cells.forEach(c => { c.loaded = cfGet(cfEl(c)); c.theirs = c.loaded; }); cfClose(); cfOK = true; if (cfBtn) cfBtn.click(); };
    root.addEventListener('click', ev => { const sv = ev.target.closest('[data-cfsave]'); if (!sv || sv.disabled) return; if (cfOK) { cfOK = false; return; } const l = cfConf(); if (!l.length) return; ev.stopImmediatePropagation(); ev.preventDefault(); cfBtn = sv; cfShow(l); }, true);
    root.addEventListener('click', ev => { if (ev.target.closest('[data-cf-mine]')) cfFinish(false); else if (ev.target.closest('[data-cf-theirs]')) cfFinish(true); else if (ev.target === cfScrim) cfClose(); });
    document.addEventListener('keydown', ev => { if (ev.key === 'Escape' && cfScrim.style.display === 'flex') { ev.preventDefault(); cfClose(); if (cfBtn) cfBtn.focus(); } });
    if (CF.open) { cfBtn = root.querySelector('[data-cfsave]'); if (typeof setDirty === 'function') setDirty(true); if (typeof upd === 'function') upd(); const l = cfConf(); if (l.length) cfShow(l); }
"""
def cfextra(cells,openit=True,who=CF_WHO): return EXTRA_CF.replace('__CFG__',json.dumps({'who':who,'open':openit,'cells':cells},ensure_ascii=False))
# ---------- JS chung đợt 3
EXTRA3=r"""
    let dirty = false; const setDirty = v => { dirty = v; const d = root.querySelector('[data-dirty]'); if (d) d.style.display = v ? '' : 'none'; };
    const LVN = ['Rất yếu', 'Yếu', 'Trung bình', 'Khá', 'Tốt'];
    const refresh = () => {
      const att = root.querySelector('[data-attcount]'); if (att) { const gs = root.querySelectorAll('[data-att]'); let n = 0; gs.forEach(g => { if (g.querySelector('[aria-pressed=true]')) n++; }); att.textContent = 'Đã điểm danh ' + n + '/' + gs.length; }
      const st = root.querySelector('[data-stcount]'); if (st) { const gs = root.querySelectorAll('[data-status]:not([data-aux])'); let n = 0; gs.forEach(g => { if (g.querySelector('[aria-pressed=true]')) n++; }); st.textContent = 'Có trạng thái ' + n + '/' + gs.length; }
    };
    const afterPick = b => {
      const g = b.parentElement;
      if (g.hasAttribute('data-lv')) { const l = g.parentElement.querySelector('.lvl'); const v = +b.getAttribute('data-v'); if (l) l.textContent = 'Mức ' + v + ' · ' + LVN[v - 1]; }
      if (g.hasAttribute('data-status')) {
        const it = g.closest('[data-item]'); const v = b.getAttribute('data-v');
        const sc = it.querySelector('[data-score]'); const needs = (v === 'cham' || v === 'chua_xong');
        if (sc) { if (sc.matches('input')) { sc.disabled = !needs; if (!needs) sc.value = ''; } else sc.style.display = needs ? '' : 'none'; }
        const nt = it.querySelector('[data-note]'); if (nt) nt.textContent = b.getAttribute('data-hint') || '';
      }
      refresh();
    };
    root.addEventListener('click', ev => { const sv = ev.target.closest('[data-needlines]'); if (!sv) return; const n = Array.from(root.querySelectorAll('[data-lines] input')).filter(i => i.value.trim()).length; if (!n) { ev.stopImmediatePropagation(); ev.preventDefault(); toast('Cần ít nhất một dòng nội dung.'); } }, true);
    root.addEventListener('click', ev => {
      const b = ev.target.closest('[data-pick] button'); if (b && !b.disabled) { b.parentElement.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', 'false')); b.setAttribute('aria-pressed', 'true'); setDirty(true); afterPick(b); return; }
      if (ev.target.closest('[data-rest]')) { root.querySelectorAll('[data-att]').forEach(g => { if (!g.querySelector('[aria-pressed=true]')) { const o = g.querySelector('[data-s=ok]'); o.setAttribute('aria-pressed', 'true'); } }); setDirty(true); refresh(); toast('Các em chưa điểm danh đã chọn Có mặt. Nhớ bấm Lưu.'); return; }
      if (ev.target.closest('[data-addline]')) { const box = root.querySelector('[data-lines]'); const n = box.children.length + 1; const d = document.createElement('div'); d.className = 'ln'; d.innerHTML = '<input aria-label="Dòng nội dung ' + n + '" placeholder="Nhập một nội dung của buổi"><button class="hmt-iconbtn" type="button" aria-label="Xoá dòng" data-delline="1"><svg class="hmt-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M19 6l-1 14H6L5 6"/></svg></button>'; box.appendChild(d); d.querySelector('input').focus(); setDirty(true); return; }
      const dl = ev.target.closest('[data-delline]'); if (dl) { const box = root.querySelector('[data-lines]'); if (box.children.length > 1) { dl.parentElement.remove(); setDirty(true); } else toast('Cần ít nhất một dòng nội dung.'); return; }
      if (ev.target.closest('[data-back]')) { if (dirty) root.querySelector('[data-dlg="roi"]').style.display = 'flex'; else toast('Quay lại các bước của buổi (màn GV-04).'); return; }
      if (ev.target.closest('[data-leave-ok]')) { root.querySelector('[data-dlg="roi"]').style.display = 'none'; setDirty(false); toast('Đã rời màn, bỏ thay đổi chưa lưu.'); return; }
      if (ev.target.closest('[data-save]')) setTimeout(() => setDirty(false), 950);
    });
    root.addEventListener('input', ev => {
      if (ev.target.closest('input.c')) { const i = ev.target; i.value = i.value.replace(/[^1-5]/g, '').slice(0, 1); }
      if (ev.target.matches('input,textarea')) setDirty(true);
    });
    root.addEventListener('change', ev => { if (ev.target.matches('[data-nobtvn]')) { const f = root.querySelector('[data-btvnbox]'); if (f) { f.style.opacity = ev.target.checked ? '.45' : ''; f.querySelectorAll('textarea').forEach(t => t.disabled = ev.target.checked); } setDirty(true); } });
    root.addEventListener('keydown', ev => {
      const t = ev.target; if (t.matches('input,textarea')) return;
      const tr = t.closest('tr[data-r]'); if (!tr) return;
      const rows = Array.from(root.querySelectorAll('tr[data-r]'));
      const grp = tr.querySelector('[data-pick]');
      if (/^[1-9]$/.test(ev.key) && grp) { const bs = grp.querySelectorAll('button:not(:disabled)'); const bt = bs[+ev.key - 1]; if (bt) { ev.preventDefault(); bt.click(); const nx = rows[rows.indexOf(tr) + 1]; if (nx) { const f = nx.querySelector('[data-pick] button'); if (f) f.focus(); } } return; }
      if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') { const nx = rows[rows.indexOf(tr) + (ev.key === 'ArrowDown' ? 1 : -1)]; if (nx) { ev.preventDefault(); const f = nx.querySelector('[data-pick] button'); if (f) f.focus(); } }
    });
    root.addEventListener('focusin', ev => { const tr = ev.target.closest('tr[data-r]'); if (!tr) return; root.querySelectorAll('tr.cur').forEach(x => x.classList.remove('cur')); tr.classList.add('cur'); });
    root.addEventListener('click', ev => { const nv = ev.target.closest('[data-nav]'); if (!nv) return; if (dirty) { ev.stopPropagation(); root.querySelector('[data-dlg="roi"]').style.display = 'flex'; } }, true);
    refresh();
"""
EXTRA5 = r"""
    // Đổi em đã chấm nhận xét sang Vắng: hỏi trước (điểm đã nhập sẽ không được tính, đổi lại Có mặt thì hiện lại).
    let pendingVang = null;
    root.addEventListener('click', ev => {
      const b = ev.target.closest('[data-att][data-graded] button[data-s=abs]'); if (!b || b.disabled) return;
      const cur = b.parentElement.querySelector('[aria-pressed=true]'); if (cur && cur.getAttribute('data-s') === 'abs') return;
      ev.stopPropagation(); ev.preventDefault(); pendingVang = b;
      const it = b.closest('[data-item]') || b.closest('tr'); root.querySelector('[data-vname]').textContent = it.querySelector('b').textContent;
      root.querySelector('[data-dlg="vang"]').style.display = 'flex';
    }, true);
    root.addEventListener('click', ev => {
      if (ev.target.closest('[data-vang-ok]')) { if (pendingVang) { pendingVang.parentElement.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', 'false')); pendingVang.setAttribute('aria-pressed', 'true'); setDirty(true); refresh(); } pendingVang = null; root.querySelector('[data-dlg="vang"]').style.display = 'none'; }
      else if (ev.target.closest('[data-dlg="vang"] [data-close]')) pendingVang = null;
    });
"""
EXTRA6 = r"""
    // GV-06: mỗi buổi phải nhập BTVN giao mới hoặc tích "Buổi này không giao BTVN" thì mới lưu được (bước 2 mới tính Xong).
    const BTVN_MSG = 'Nhập BTVN giao mới hoặc tích Buổi này không giao BTVN';
    const btvnErr = on => { const e = root.querySelector('[data-btvnerr]'); const t = root.querySelector('#btvn'); if (e) e.style.display = on ? '' : 'none'; if (t) t.classList.toggle('hmt-input-err', on); };
    root.addEventListener('click', ev => {
      const sv = ev.target.closest('[data-needbtvn]'); if (!sv) return;
      const t = root.querySelector('#btvn'); const no = root.querySelector('[data-nobtvn]');
      if (!t.value.trim() && !no.checked) { ev.stopImmediatePropagation(); ev.preventDefault(); btvnErr(true); t.focus(); toast('Chưa đủ: ' + BTVN_MSG + '.'); } else btvnErr(false);
    }, true);
    root.addEventListener('input', ev => { if (ev.target.matches('#btvn') && ev.target.value.trim()) btvnErr(false); });
    root.addEventListener('change', ev => { if (ev.target.matches('[data-nobtvn]') && ev.target.checked) btvnErr(false); });
    root.addEventListener('click', ev => { if (ev.target.closest('[data-addline]')) { const w = root.querySelector('[data-addwarn]'); if (w) w.style.display = ''; } });
"""
def PP(root,title,w,h,inner,more=''): return page(root,title,w,h,inner,EXTRA_PC+EXTRA3+more)
def backfix(h): return h.replace('data-toast="Quay lại màn trước."','data-back="1"',1)
DIRTY='<span data-dirty class="hmt-help" style="margin:0;display:none">Chưa lưu</span>'

def savefoot(label,ok,hint='',cf=False):
    return ('<div style="padding:10px 12px 12px;background:var(--bg-surface);border-top:1px solid var(--divider)"><button class="hmt-btn hmt-btn-primary hmt-btn-lg" type="button" data-save="1"'+(' data-cfsave="1"' if cf else '')+' data-ok="%s" style="width:100%%;min-height:48px">%s</button>'
            '<span class="hmt-help" style="display:block;text-align:center;margin:6px 0 0">%s%s</span></div>')%(ok,label,DIRTY.replace('margin:0;display:none','margin:0 6px 0 0;display:none'),hint)

def statescreen(code,name,kind,sub=SUB):
    if kind=='tai':
        body='<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:8px"><i class="sk" style="width:40%;height:14px"></i><i class="sk" style="width:100%;height:6px"></i></div>'+sk(4); t='đang tải'; s=sub
    else:
        body=empty(IC_L,'Bạn không xem được buổi này','Giáo viên và trợ giảng chỉ thấy buổi của lớp mình được phân công (R-GV-08, R-GV-09). Nếu đây là lớp của bạn, hãy liên hệ quản trị viên.','Về trang Hôm nay','Về trang Hôm nay (màn GV-02).'); t='không có quyền'; s=''
    return PP('kg','%s · %s · %s (điện thoại)'%(code,name,t),390,844,phone('kg',name,s,body,back=True))

# =====================================================================
# GV-05 Điểm danh
ATT=[('ok','Có mặt'),('late','Đi muộn'),('abs','Vắng có phép'),('abs','Vắng không phép')]
STU5=[('Trần Gia Hân',0,'Đã vào lớp'),('Đỗ Phương Thảo',1,'Đã nhắc vào lớp'),('Bùi Tuệ Minh',2,'Xin nghỉ học'),('Vũ Hải Đăng',None,'Không nghe máy')]
GRADED={'Trần Gia Hân','Đỗ Phương Thảo'}  # em đã có điểm chấm nhận xét ở bước 3
# Khung "hai người cùng sửa một ô": Minh và Đăng là hai ô mình đã sửa, Lê Thu Hà cũng sửa từ lúc mình mở màn
STU5C=[('Trần Gia Hân',0,'Đã vào lớp'),('Đỗ Phương Thảo',1,'Đã nhắc vào lớp'),('Bùi Tuệ Minh',0,'Xin nghỉ học'),('Vũ Hải Đăng',1,'Không nghe máy')]
CF5=[{'sel':'[data-att]','i':2,'name':'Bùi Tuệ Minh','crit':'Điểm danh','loaded':'Vắng có phép','theirs':'Vắng không phép'},
     {'sel':'[data-att]','i':3,'name':'Vũ Hải Đăng','crit':'Điểm danh','loaded':'','theirs':'Có mặt'}]
def attbtns(sel,dis=False,cls='',graded=False):
    return '<div class="att %s" data-pick data-att%s role="group" aria-label="Trạng thái điểm danh">'%(cls,' data-graded="1"' if graded else '')+''.join('<button type="button" data-s="%s" data-v="%d" aria-pressed="%s"%s>%s</button>'%(s,i,'true' if sel==i else 'false',' disabled' if dis else '',n) for i,(s,n) in enumerate(ATT))+'</div>'
def gv05_dt(done=False,conflict=False):
    cards=''
    for n,sel,ops in (STU5C if conflict else STU5):
        if done and sel is None: sel=0
        cards+='<div class="hmt-box" data-item style="padding:12px;display:flex;flex-direction:column;gap:8px"><div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><b style="font-size:15px">%s</b><span class="hmt-tag" title="Ghi chú vận hành">Vận hành: %s</span></div>%s%s</div>'%(n,ops,('<span class="hmt-help" style="margin:0">Đã chấm nhận xét ở bước 3. Đổi sang Vắng thì điểm không được tính.</span>' if (n in GRADED and not done) else ''),attbtns(sel,done,'',n in GRADED))
    top=('<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:8px"><div style="display:flex;justify-content:space-between;align-items:center"><b data-attcount>Đã điểm danh 3/4</b>%s</div>'%('' if done else '<button class="hmt-btn" type="button" data-rest="1">Còn lại: Có mặt</button>')
         +'<span class="hmt-help" style="margin:0">Ô của giáo viên là trạng thái chính thức. Ghi chú vận hành chỉ để tham khảo (R-DD-02). Ô trống là chưa điểm danh.</span></div>')
    if done: top='<div class="hmt-alert hmt-alert-info" role="alert">'+IC_I.replace('hmt-ic-lg','')+'<span><b>Buổi đã Done: chỉ xem.</b> Sai thì Trưởng cơ sở sửa ở BUOI-14.</span></div>'+top.replace('Đã điểm danh 3/4','Đã điểm danh 4/4')
    foot='<div class="hmt-help" style="padding:12px;text-align:center;background:var(--bg-surface);border-top:1px solid var(--divider);margin:0">Không sửa được ở cổng giáo viên.</div>' if done else savefoot('Lưu điểm danh','Đã lưu điểm danh. Trạng thái của giáo viên là chính thức (R-DD-02).','Bấm Lưu mới ghi. Không tự lưu.',cf=conflict)
    if done: cards=cards.replace('Đã vào lớp','Đã vào lớp')
    h=backfix(phone('kg','Điểm danh',SUB,top+cards,back=True,foot=foot))
    if conflict: return PP('kg','GV-05 · Điểm danh · hai người cùng sửa một ô (điện thoại)',390,844,with_dlg(with_dlg(with_dlg(h,roi(340)),vang_dlg(340)),cf_dlg(340)),EXTRA5+cfextra(CF5))
    return PP('kg','GV-05 · Điểm danh · %s(điện thoại)'%('buổi đã Done, chỉ xem ' if done else ''),390,844,with_dlg(with_dlg(h,roi(340)),vang_dlg(340)),EXTRA5)
def gv05_chua_chot():
    body=('<div class="hmt-alert hmt-alert-info" role="alert">'+IC_I.replace('hmt-ic-lg','')+'<span><b>Buổi chưa chốt danh sách.</b> Chưa có dòng điểm danh nên chưa điểm danh được. Giáo viên không tạo dòng điểm danh (R-GV-08, R-GIO-02).</span></div>'
          +empty(IC_C,'Chưa có danh sách để điểm danh','Danh sách sẽ được hệ thống chốt trước giờ học. Khi chốt xong, các em hiện ở đây.','Về các bước của buổi','Về các bước của buổi (màn GV-04).'))
    return PP('kg','GV-05 · Điểm danh · buổi chưa chốt danh sách (điện thoại)',390,844,phone('kg','Điểm danh','Đại số 8 · cơ bản A · Buổi 1 · 25/10 17:00',body,back=True))
def gv05_pc(conflict=False):
    rows=''
    for r,(n,sel,ops) in enumerate(STU5C if conflict else STU5):
        rows+='<tr data-r="%d" data-item><td><b>%s</b>%s</td><td>%s</td><td>%s</td></tr>'%(r,n,'<div class="hmt-help" style="margin:0">Đã chấm nhận xét</div>' if n in GRADED else '','<span class="hmt-tag">%s</span>'%ops,attbtns(sel,False,'row',n in GRADED))
    table=('<table class="hmt-table" style="width:100%"><thead><tr><th style="min-width:200px">Học sinh</th><th style="min-width:180px">Ghi chú vận hành (chỉ xem)</th><th>Trạng thái chính thức (giáo viên)</th></tr></thead><tbody>'+rows+'</tbody></table>')
    left=('<section class="hmt-box" style="flex:1;min-width:0;padding:0;display:flex;flex-direction:column"><div style="flex:1;overflow:auto">'+table+'</div>'
          '<div class="hmt-help" style="padding:10px 16px;margin:0;border-top:1px solid var(--divider)">Bấm 1–4 chọn trạng thái (1 Có mặt · 2 Đi muộn · 3 Vắng có phép · 4 Vắng không phép), tự sang em kế. Mũi tên lên xuống đổi hàng. Ô trống là chưa điểm danh. Không tự lưu: bấm Lưu.</div></section>')
    side=('<aside class="hmt-box" style="width:320px;padding:16px;display:flex;flex-direction:column;gap:10px;align-self:flex-start"><b>Ghi chú</b>'
          '<span class="hmt-help" style="margin:0">Ô của giáo viên quyết định trạng thái chính thức. Vận hành ghi riêng kèm lý do liên hệ; giáo viên chỉ xem (R-DD-02, R-DD-03).</span>'
          '<span class="hmt-help" style="margin:0">Giáo viên không tạo dòng điểm danh, không đổi tình trạng buổi (R-GV-08).</span></aside>')
    head=DIRTY+'<b class="hmt-num" data-attcount>Đã điểm danh 3/4</b><button class="hmt-btn" type="button" data-rest="1">Còn lại: Có mặt</button><button class="hmt-btn hmt-btn-primary" type="button" data-save="1"'+(' data-cfsave="1"' if conflict else '')+' data-ok="Đã lưu cả bảng điểm danh.">Lưu</button>'
    crumb='Hôm nay › <button type="button" data-nav="Về các bước của buổi (màn GV-04)." style="border:0;background:none;padding:0;font:inherit;color:inherit;text-decoration:underline;cursor:pointer">Buổi dạy</button> › Điểm danh'
    h=pcshell('Hôm nay',crumb,'Điểm danh · '+SUB[:SUB.index(' · 24/10')]+'','<div style="display:flex;gap:16px;align-items:flex-start;height:100%">'+left+side+'</div>',dlg=roi(460)+vang_dlg(460)+(cf_dlg(460) if conflict else ''),extra_head=head).replace('class="kg"','class="k14"',1)
    return PP('k14','GV-05 · Điểm danh%s (laptop)'%(' · hai người cùng sửa một ô' if conflict else ''),1440,900,h,EXTRA5+(cfextra(CF5) if conflict else ''))

# =====================================================================
# GV-06 Nội dung buổi + giao BTVN
LINES=['Phương trình bậc nhất một ẩn','Giải bài toán bằng cách lập phương trình','Bất đẳng thức cơ bản']
LOCK=ic('<rect width="18" height="11" x="3" y="11" rx="2" ry="2" /><path d="M7 11V7a5 5 0 0 1 10 0v4" />')
SAUCHAM_TOP=('<div class="hmt-alert hmt-alert-info" role="alert">'+IC_I.replace('hmt-ic-lg','')+'<span><b>Sửa nội dung sau khi đã chấm.</b> Dòng đã có điểm vận dụng thì không xoá được. Đổi chữ thì được. Thêm dòng mới thì em đã chấm hiện «Thiếu 1 mục» ở bước 3 (R-GV-07).</span></div>'
  '<div class="hmt-alert hmt-alert-warning" role="alert" data-addwarn style="display:none"><span><b>Đã thêm 1 dòng.</b> 3 em có mặt đã chấm sẽ hiện «Thiếu 1 mục» ở bước 3, cần chấm bổ sung.</span></div>')
def lines_html(ls,locked=()):
    # locked: chỉ số dòng đã có điểm vận dụng của em → không xoá được, đổi chữ thì được (R-GV-07)
    out=''
    for i,l in enumerate(ls):
        if i in locked:
            out+=('<div style="display:flex;flex-direction:column;gap:4px"><div class="ln"><input aria-label="Dòng nội dung %d" data-val="%s"><button class="hmt-iconbtn" type="button" aria-label="Không xoá được: đã có điểm vận dụng" title="Không xoá được: đã có điểm vận dụng" disabled>%s</button></div>'
                  '<span class="hmt-help" style="margin:0 2px">Đã có điểm vận dụng của 3 em: không xoá được, đổi chữ thì được.</span></div>')%(i+1,l,LOCK)
        else:
            out+='<div class="ln"><input aria-label="Dòng nội dung %d" data-val="%s"><button class="hmt-iconbtn" type="button" aria-label="Xoá dòng" data-delline="1">%s</button></div>'%(i+1,l,TRASH)
    return '<div data-lines style="display:flex;flex-direction:column;gap:8px">'+out+'</div>'
def btvn_html(empty_=False):
    return ('<div data-btvnbox style="display:flex;flex-direction:column;gap:6px"><label style="font-size:14px;font-weight:600" for="btvn">Bài tập về nhà giao mới <span class="hmt-req">*</span></label><textarea id="btvn" class="ta%s" placeholder="Ví dụ: Bài 6 đến bài 10 trang 45">%s</textarea><span class="errt" data-btvnerr style="display:%s">Nhập BTVN giao mới hoặc tích Buổi này không giao BTVN</span></div>'
            '<label style="display:flex;gap:8px;align-items:center;font-size:14px;min-height:44px"><input type="checkbox" data-nobtvn> Buổi này không giao BTVN</label>'
            '<span class="hmt-help" style="margin:0">Phải nhập BTVN giao mới hoặc tích không giao thì bước 2 mới tính Xong (R-GIO-06).</span>')%(' hmt-input-err' if empty_ else '','' if empty_ else 'Bài 6 đến bài 10 trang 45','' if empty_ else 'none')
def gv06_dt(empty_=False,sau_cham=False,thieu_btvn=False):
    if empty_:
        lines=empty(IC_C,'Chưa có dòng nội dung','Mỗi dòng nội dung sẽ thành một mục chấm vận dụng ở bước 3 (R-GV-07).','Thêm dòng đầu tiên','Thêm dòng (bấm Thêm dòng ở khung có dữ liệu).')
        add=''
    else:
        lines=lines_html(LINES,(0,1) if sau_cham else ()); add='<button class="hmt-btn" type="button" data-addline="1">%s Thêm dòng</button>'%PLUS
    body=('<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:10px"><div><b>Nội dung buổi</b><div class="hmt-help" style="margin:2px 0 0">Mỗi dòng là một mục chấm vận dụng ở bước 3 (R-GV-07).</div></div>'+lines+add+'</div>'
          '<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:10px"><b>Giao BTVN cho buổi sau</b>'+btvn_html(thieu_btvn)+'</div>')
    if sau_cham: body=SAUCHAM_TOP+body
    h=backfix(phone('kg','Nội dung buổi và BTVN',SUB,body,back=True,foot=savefoot('Lưu','Đã lưu nội dung buổi và BTVN.','Cần ít nhất một dòng nội dung và BTVN (hoặc tích không giao). Không tự lưu.').replace('data-save="1"','data-save="1" data-needlines="1" data-needbtvn="1"')))
    t='chưa có dòng ' if empty_ else ('đã chấm vận dụng, sửa nội dung ' if sau_cham else ('thiếu BTVN giao mới ' if thieu_btvn else ''))
    return PP('kg','GV-06 · Nội dung buổi và BTVN · %s(điện thoại)'%t,390,844,with_dlg(h,roi(340)),EXTRA6)
def gv06_pc(sau_cham=False):
    left=('<section class="hmt-box" style="flex:1;min-width:0;padding:16px;display:flex;flex-direction:column;gap:10px"><div><b style="font-size:16px">Nội dung buổi</b><div class="hmt-help" style="margin:2px 0 0">Mỗi dòng là một mục chấm vận dụng ở bước 3 (R-GV-07).</div></div>'+(SAUCHAM_TOP if sau_cham else '')+lines_html(LINES,(0,1) if sau_cham else ())+'<div><button class="hmt-btn" type="button" data-addline="1">%s Thêm dòng</button></div></section>'%PLUS)
    right='<section class="hmt-box" style="width:460px;padding:16px;display:flex;flex-direction:column;gap:10px;align-self:flex-start"><b style="font-size:16px">Giao BTVN cho buổi sau</b>'+btvn_html()+'</section>'
    head=DIRTY+'<button class="hmt-btn hmt-btn-primary" type="button" data-save="1" data-needlines="1" data-needbtvn="1" data-ok="Đã lưu nội dung buổi và BTVN.">Lưu</button>'
    crumb='Hôm nay › <button type="button" data-nav="Về các bước của buổi (màn GV-04)." style="border:0;background:none;padding:0;font:inherit;color:inherit;text-decoration:underline;cursor:pointer">Buổi dạy</button> › Nội dung buổi và BTVN'
    h=pcshell('Hôm nay',crumb,'Nội dung buổi và BTVN · '+SUB[:SUB.index(' · 24/10')]+'','<div style="display:flex;gap:16px;align-items:flex-start">'+left+right+'</div>',dlg=roi(460),extra_head=head).replace('class="kg"','class="k14"',1)
    return PP('k14','GV-06 · Nội dung buổi và BTVN%s (laptop)'%(' · đã chấm vận dụng, sửa nội dung' if sau_cham else ''),1440,900,h,EXTRA6)

# =====================================================================
# GV-07 Chấm nhận xét
CRIT=[('Thái độ',['Tập trung','Chủ động','Tinh thần học tập']),('Kiến thức',['Nắm kiến thức','Hiểu bản chất','Ghi nhớ']),('Vận dụng',LINES)]
def pills(cur,dis=False):
    return '<div class="hmt-pills" data-pick data-lv role="group" aria-label="Điểm 1 đến 5">'+''.join('<button type="button" data-v="%d" aria-pressed="%s" style="min-width:44px;min-height:44px"%s>%d</button>'%(i,'true' if cur==i else 'false',' disabled' if dis else '',i) for i in range(1,6))+'</div>'
def critblock(vals,dis=False,msg='Không chấm'):
    out='';k=0
    for g,cs in CRIT:
        out+='<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:12px"><b>%s ▸ %d</b>'%(g,len(cs))
        for c in cs:
            v=vals[k];k+=1
            out+='<div style="display:flex;flex-direction:column;gap:6px"><span style="font-size:14px">%s</span>%s<span class="lvl hmt-help" style="margin:0">%s</span></div>'%(c,pills(v,dis),('Mức %d · %s'%(v,LV[v-1])) if v else (msg if dis else 'Chưa chấm (khác điểm 0)'))
        out+='</div>'
    return out
def ds_dlg(dang='Chưa chấm'):
    row=lambda n,t,tone,cur=False:'<li style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding:10px 0;border-bottom:1px solid var(--divider)"><span style="font-size:14px">%s%s</span>%s</li>'%(n,' <span class="hmt-help" style="margin:0">(đang chấm)</span>' if cur else '',tag(t,tone))
    return ('<div class="hmt-scrim" data-dlg="ds" style="position:absolute;inset:0;z-index:50;align-items:center;justify-content:center;padding:0;display:none"><div class="hmt-dialog" role="dialog" aria-label="Danh sách em" style="width:340px;flex:0 0 340px;max-width:calc(100% - 24px)"><div class="hmt-dialog-h"><h2>Danh sách em</h2><button class="hmt-iconbtn x" type="button" aria-label="Đóng" data-close="1">'+X+'</button></div>'
      '<div class="hmt-dialog-b"><ul style="margin:0;padding:0;list-style:none">'+row('Trần Gia Hân','Đủ','ok')+row('Đỗ Phương Thảo','Chưa đủ','warn',True)+row('Bùi Tuệ Minh · Vắng có phép','Không chấm','')+row('Vũ Hải Đăng',dang,'')+'</ul></div>'
      '<div class="hmt-dialog-f"><button class="hmt-btn hmt-btn-primary" type="button" data-close="1">Đóng</button></div></div></div>')
CF7=[{'sel':'[data-pick][data-lv]','i':0,'name':'Đỗ Phương Thảo','crit':'Thái độ ▸ Tập trung','loaded':'3','theirs':'4'},
     {'sel':'[data-pick][data-lv]','i':1,'name':'Đỗ Phương Thảo','crit':'Thái độ ▸ Chủ động','loaded':'3','theirs':'2'}]
def gv07_dt(absent=False,conflict=False):
    if absent:
        nm,st='Bùi Tuệ Minh','Vắng có phép'
        top='<div class="hmt-alert hmt-alert-info" role="alert">'+IC_I.replace('hmt-ic-lg','')+'<span><b>Em vắng có phép: không chấm.</b> Không nhập điểm, không cần lời nhắn phụ huynh (R-GV-04).</span></div>'
        body=critblock([None]*9,True)+'<div class="hmt-box" style="padding:12px 14px;opacity:.55"><b>Lời nhắn phụ huynh</b><textarea class="ta" disabled placeholder="Em vắng: không nhập"></textarea></div>'
        foot='<div style="padding:10px 12px 12px;background:var(--bg-surface);border-top:1px solid var(--divider)"><button class="hmt-btn hmt-btn-primary hmt-btn-lg" type="button" data-toast="Chuyển sang em tiếp theo: Vũ Hải Đăng." style="width:100%;min-height:48px">Em tiếp theo</button></div>'
        sub='Em 3/4 · Bùi Tuệ Minh'
    else:
        nm,st='Đỗ Phương Thảo','Có mặt'
        top=''
        body=critblock([5,4,4,None,None,None,None,None,None] if conflict else [3,3,4,None,None,None,None,None,None])+'<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:6px"><label for="msg" style="font-size:14px;font-weight:600">Lời nhắn phụ huynh <span class="hmt-req">*</span></label><textarea id="msg" class="ta" aria-required="true" placeholder="Bắt buộc với em có mặt"></textarea></div><span class="hmt-help" style="margin:0 2px">Mô tả mức là ví dụ giả. Nội dung thật theo môn nhập ở CH-07.</span>'
        foot=savefoot('Lưu và em tiếp theo','Đã lưu Đỗ Phương Thảo. Chuyển sang Vũ Hải Đăng.','Em có mặt cần đủ điểm và lời nhắn. Không tự lưu.',cf=conflict)
        sub='Em 2/4 · Đỗ Phương Thảo'
    head='<div class="hmt-box" style="padding:10px 12px;display:flex;justify-content:space-between;align-items:center;gap:8px"><div><b>%s</b><div class="hmt-help" style="margin:0">%s · đủ 1/3 em có mặt</div></div><button class="hmt-btn" type="button" data-open="ds">Danh sách em</button></div>'%(nm,st)
    h=backfix(phone('kg','Chấm nhận xét',sub,head+top+body,back=True,foot=foot))
    if conflict: return PP('kg','GV-07 · Chấm nhận xét · hai người cùng sửa một ô (điện thoại)',390,844,with_dlg(with_dlg(with_dlg(h,roi(340)),ds_dlg()),cf_dlg(340)),cfextra(CF7))
    return PP('kg','GV-07 · Chấm nhận xét · %s(điện thoại)'%('em vắng, không chấm ' if absent else 'từng em '),390,844,with_dlg(with_dlg(h,roi(340)),ds_dlg()))
def gv07_chua_dd():
    # Em chưa điểm danh: ô chấm khoá, bấm mở sang điểm danh (GV-05). R-GV-04: chỉ chấm em có mặt.
    nm='Vũ Hải Đăng'
    head='<div class="hmt-box" style="padding:10px 12px;display:flex;justify-content:space-between;align-items:center;gap:8px"><div><b>%s</b><div class="hmt-help" style="margin:0">Chưa điểm danh</div></div><button class="hmt-btn" type="button" data-open="ds">Danh sách em</button></div>'%nm
    top=('<div class="hmt-alert hmt-alert-warning" role="alert" data-toast="Mở điểm danh (màn GV-05)." style="cursor:pointer">'+IC_I.replace('hmt-ic-lg','')+'<span><b>Điểm danh em này trước.</b> Chưa biết em có mặt hay vắng nên chưa chấm được (R-GV-04).</span></div>')
    crit=critblock([None]*9,True,'Điểm danh em này trước').replace(' disabled',' aria-disabled="true" data-toast="Điểm danh em này trước: mở màn GV-05."').replace('data-pick data-lv','data-lv-off')
    body='<div style="display:flex;flex-direction:column;gap:10px;opacity:.55">'+crit+'<div class="hmt-box" style="padding:12px 14px"><b>Lời nhắn phụ huynh</b><textarea class="ta" disabled placeholder="Điểm danh em này trước"></textarea></div></div>'
    foot='<div style="padding:10px 12px 12px;background:var(--bg-surface);border-top:1px solid var(--divider)"><button class="hmt-btn hmt-btn-primary hmt-btn-lg" type="button" data-toast="Mở điểm danh (màn GV-05)." style="width:100%;min-height:48px">Điểm danh em này</button></div>'
    h=backfix(phone('kg','Chấm nhận xét','Em 4/4 · Vũ Hải Đăng',head+top+body,back=True,foot=foot))
    return PP('kg','GV-07 · Chấm nhận xét · em chưa điểm danh (điện thoại)',390,844,with_dlg(with_dlg(h,roi(340)),ds_dlg('Chưa điểm danh')))
def gv07_trong():
    body=empty(IC_C,'Chưa có em có mặt để chấm','Điểm danh xong mới chấm được. Em vắng không phải chấm (R-GV-04).','Mở bước điểm danh','Mở bước điểm danh (màn GV-05).')
    return PP('kg','GV-07 · Chấm nhận xét · chưa có em có mặt (điện thoại)',390,844,phone('kg','Chấm nhận xét',SUB,body,back=True))
DATAVAL = "root.querySelectorAll('input[data-val]').forEach(i => { i.value = i.getAttribute('data-val'); }); if (typeof upd === 'function') upd();\n"
CF7PC=[{'sel':'input.c[data-r="1"][data-c="0"]','name':'Đỗ Phương Thảo','crit':'Thái độ ▸ Tập trung','loaded':'3','theirs':'4'},
       {'sel':'input.c[data-r="1"][data-c="1"]','name':'Đỗ Phương Thảo','crit':'Thái độ ▸ Chủ động','loaded':'3','theirs':'2'}]
def gv07_pc(conflict=False,chua_dd=False):
    ns={'ic':ic,'I':I,'TABS':K.TABS,'page':page}
    src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'k14_block.py'),encoding='utf-8').read()
    src=src.replace("['Nội dung 1','Nội dung 2']",repr(LINES)).replace("Vận dụng',[","Vận dụng',[")
    src=src.replace("['4','5','4','5','4','4','4','5']","['4','5','4','5','4','4','4','5','4']").replace("['3','3','4','','','','',''],''","%s,''"%repr(['5','4','4','','','','','',''] if conflict else ['3','3','4','','','','','','']))
    src=src.replace("min-width:72px;font-weight:500","min-width:96px;font-weight:500").replace("min-width:1180px","min-width:1320px")
    src=src.replace("FRAMES['KG_K14']","_unused")
    src=src.replace("_unused=","_unused=").replace("0|)","0|)")
    exec(src.split("FRAMES['KG_K14']")[0] if "FRAMES['KG_K14']" in src else src,ns)
    k14=ns['k14'];extra=ns['extra']
    # ô có điểm sẵn: đặt giá trị bằng script (data-val), vì thuộc tính value làm ô bị khoá khi gõ
    k14=re.sub(r'(<input class="(?:c|hmt-input m)"[^>]*?) value="([^"]*)"',r'\1 data-val="\2"',k14)
    if chua_dd:
        # Em chưa điểm danh: ô chấm khoá, ghi "Điểm danh em này trước", bấm mở sang GV-05 (R-GV-04)
        flat=ns['FLAT']
        cells=''.join('<td style="text-align:center%s"><input class="c" inputmode="numeric" maxlength="1" aria-label="Vũ Hải Đăng, %s" data-r="3" data-c="%d" readonly tabindex="-1" aria-disabled="true" data-toast="Điểm danh em này trước: mở màn GV-05." style="cursor:pointer"></td>'%(';border-left:1px solid var(--divider)' if c in (0,3,6) else '',f,c) for c,f in enumerate(flat))
        row=('<tr data-r="3" data-locked="1" style="opacity:.55"><td style="position:sticky;left:0;z-index:1;background:var(--bg-surface)"><b>Vũ Hải Đăng</b><div style="margin-top:2px"><span class="hmt-tag hmt-tag-warning">Chưa điểm danh</span></div><div class="hmt-help" style="margin:4px 0 0">Điểm danh em này trước</div></td>'+cells+
             '<td style="border-left:1px solid var(--divider)"><button class="hmt-btn" type="button" data-toast="Mở điểm danh (màn GV-05).">Điểm danh em này trước</button></td></tr>')
        k14,n=re.subn(r'<tr data-r="3"[^>]*>.*?</tr>',lambda m:row,k14,count=1,flags=re.S);assert n==1
        extra=extra.replace("input.c:not(:disabled)","input.c:not(:disabled):not([readonly])")
        extra=extra.replace("if (tr.hasAttribute('data-absent')) return;","if (tr.hasAttribute('data-absent') || tr.hasAttribute('data-locked')) return;")
        k14=k14.replace('Đủ 1/3 em có mặt','Đủ 1/2 em có mặt')
    if conflict:
        k14=k14.replace('data-save="1"','data-save="1" data-cfsave="1"',1)
        k14=with_dlg(k14,cf_dlg(460))
        extra=extra+DATAVAL+cfextra(CF7PC)
    else: extra=extra+DATAVAL
    t='GV-07 · Chấm nhận xét%s (laptop, bảng chấm nhanh)'%(' · hai người cùng sửa một ô' if conflict else (' · em chưa điểm danh' if chua_dd else ''))
    return page('k14',t,1440,900,k14,extra)

# =====================================================================
# GV-08 Chấm BTVN buổi trước
ST=[('cham','Đã chấm','Điểm 1–5.'),('chua_xong','Làm chưa xong','Làm chưa xong vẫn có điểm 1–5 (R-GV-11).'),('khong_lam','Không làm','Không làm không phải điểm 0; tính vào tỉ lệ làm bài (R-GV-12).'),('nop_sau','Nộp sau','Chờ cập nhật ở buổi sau; sửa điểm được mà không mở lại buổi cũ (R-GV-11).'),('khong_ap_dung','Không áp dụng','Vắng buổi giao bài hoặc giáo viên miễn; không tính vào tỉ lệ (R-GV-12).')]
def stbtns(sel,cls='',n=5):
    return '<div class="seg %s" data-pick data-status role="group" aria-label="Trạng thái BTVN">'%cls+''.join('<button type="button" data-v="%s" data-hint="%s" aria-pressed="%s">%s%s</button>'%(k,note,'true' if sel==k else 'false',('%d '%(i+1)) if cls=='row' else '',lab) for i,(k,lab,note) in enumerate(ST[:n]))+'</div>'
SEL8=[('Trần Gia Hân','cham',4),('Đỗ Phương Thảo','chua_xong',3),('Vũ Hải Đăng',None,None)]
# Em vắng buổi giao bài (Buổi 4, 21/10) là Vũ Hải Đăng; Trần Gia Hân có mặt Buổi 4 và BTVN Đã chấm (5) như ở GV-13.
SEL8V=[('Trần Gia Hân','cham',4),('Đỗ Phương Thảo','chua_xong',3),('Vũ Hải Đăng','khong_ap_dung',None)]
# Khung hai người cùng sửa một ô: Thảo (điểm) và Đăng (trạng thái) là hai ô mình đã sửa, Lê Thu Hà cũng sửa từ lúc mình mở màn
SEL8C=[('Trần Gia Hân','cham',4),('Đỗ Phương Thảo','chua_xong',4),('Vũ Hải Đăng','cham',5)]
CF8=[{'sel':'[data-item] [data-score] [data-pick]','i':1,'name':'Đỗ Phương Thảo','crit':'Điểm BTVN','loaded':'3','theirs':'2'},
     {'sel':'[data-item] [data-status]','i':2,'name':'Vũ Hải Đăng','crit':'Trạng thái BTVN','loaded':'','theirs':'Không làm'}]
CF8PC=[{'sel':'tr[data-r="1"] input.c','name':'Đỗ Phương Thảo','crit':'Điểm BTVN','loaded':'3','theirs':'2'},
       {'sel':'tr[data-r="2"] [data-status]','name':'Vũ Hải Đăng','crit':'Trạng thái BTVN','loaded':'','theirs':'Không làm'}]
NOTE8=lambda sel:dict((k,n) for k,l,n in ST).get(sel,'Chọn một trạng thái. Mỗi em một trạng thái cho mỗi bài.')
BTVN_INFO='BTVN giao ở Buổi 4 (21/10): Bài 1 đến bài 5 trang 42'
def nopsau_phone():
    return ('<div class="hmt-box" data-item style="padding:12px 14px;display:flex;flex-direction:column;gap:8px"><div><b>Bài Nộp sau chờ cập nhật · 1</b><div class="hmt-help" style="margin:2px 0 0">Cập nhật ở đây, không mở lại buổi cũ (R-GV-11).</div></div>'
            '<div style="display:flex;justify-content:space-between;gap:8px"><b style="font-size:14px">Vũ Hải Đăng</b><span class="hmt-help" style="margin:0">BTVN Buổi 3 (17/10)</span></div>'
            '<div class="seg" data-pick data-status data-aux style="grid-template-columns:1fr 1fr 1fr" role="group" aria-label="Cập nhật trạng thái">'+''.join('<button type="button" data-v="%s" data-hint="%s" aria-pressed="false">%s</button>'%(k,n,l) for k,l,n in ST[:3])+'</div>'
            '<div data-score style="display:none">'+pills(None).replace('data-lv','data-lv-off')+'</div><span class="hmt-help" data-note style="margin:0">Đang là Nộp sau.</span>'
            '<button class="hmt-btn" type="button" data-save="1" data-ok="Đã cập nhật bài Nộp sau của Vũ Hải Đăng. Buổi 3 không bị mở lại.">Cập nhật</button></div>')
NOTE_VANG='Em vắng buổi giao bài (Buổi 4, 21/10): đặt sẵn Không áp dụng, không tính vào tỉ lệ làm bài (R-GV-12). Bạn đổi được nếu em vẫn làm bài.'
def gv08_dt(vang_giao=False,conflict=False):
    cards=''
    for n,sel,sc in (SEL8V if vang_giao else (SEL8C if conflict else SEL8)):
        needs=sel in('cham','chua_xong')
        cards+=('<div class="hmt-box" data-item style="padding:12px;display:flex;flex-direction:column;gap:8px"><b style="font-size:15px">%s</b>'%n+stbtns(sel)+
                '<div data-score style="%s">%s</div><span class="hmt-help" data-note style="margin:0">%s</span></div>'%('' if needs else 'display:none',pills(sc).replace('data-lv','data-lv-off'),NOTE_VANG if (vang_giao and n=='Vũ Hải Đăng') else NOTE8(sel)))
        if vang_giao and n=='Vũ Hải Đăng': cards=cards.replace('<b style="font-size:15px">Vũ Hải Đăng</b>','<div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><b style="font-size:15px">Vũ Hải Đăng</b><span class="hmt-tag">Vắng buổi giao bài</span></div>')
    top='<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:6px"><div style="display:flex;justify-content:space-between"><b data-stcount>Có trạng thái %s/3</b></div><span class="hmt-help" style="margin:0">%s. Chấm trong hạn hoàn tất của buổi này (R-GV-10).</span></div>'%('3' if (vang_giao or conflict) else '2',BTVN_INFO)
    vang=''
    if vang_giao:
        vang=('<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:8px"><div><b>Em vắng buổi này · 1</b><div class="hmt-help" style="margin:2px 0 0">Không phải chấm ở buổi này (R-GV-11).</div></div>'
              '<div style="display:flex;justify-content:space-between;gap:8px"><b style="font-size:14px">Bùi Tuệ Minh</b>'+tag('Vắng có phép','')+'</div>'
              '<span class="hmt-help" style="margin:0">Em vắng buổi này nên chưa phải chấm. Bài của em vào Cần làm, mục Bài Nộp sau chờ cập nhật. Khi em nộp bài, chấm ở đó.</span>'
              '<button class="hmt-btn" type="button" data-toast="Chuyển sang: Cần làm (màn GV-12).">Mở Cần làm</button></div>')
    h=backfix(phone('kg','Chấm BTVN buổi trước',SUB,top+cards+vang+nopsau_phone(),back=True,foot=savefoot('Lưu','Đã lưu trạng thái BTVN.','Em có mặt cần một trạng thái. Không tự lưu.',cf=conflict)))
    if conflict: return PP('kg','GV-08 · Chấm BTVN buổi trước · hai người cùng sửa một ô (điện thoại)',390,844,with_dlg(with_dlg(h,roi(340)),cf_dlg(340)),cfextra(CF8))
    return PP('kg','GV-08 · Chấm BTVN buổi trước · %s(điện thoại)'%('em vắng buổi giao bài ' if vang_giao else ''),390,844,with_dlg(h,roi(340)))
def gv08_trong():
    body=empty(IC_C,'Buổi trước không giao BTVN','Buổi trước đã đánh dấu không giao BTVN nên bước này tự bỏ qua, không cần làm gì và không chặn Done (QĐ-Đ22, R-GIO-06).','Về các bước của buổi','Về các bước của buổi (màn GV-04).')
    return PP('kg','GV-08 · Chấm BTVN buổi trước · buổi trước không giao BTVN (điện thoại)',390,844,phone('kg','Chấm BTVN buổi trước',SUB,body,back=True))
def gv08_dau_lop():
    body=empty(IC_C,'Buổi đầu của lớp','Lớp chưa có buổi trước nên không có BTVN để chấm. Bước này tự bỏ qua, không chặn Done và không chặn dấu thời hạn (R-GIO-06).','Về các bước của buổi','Về các bước của buổi (màn GV-04).')
    return PP('kg','GV-08 · Chấm BTVN buổi trước · buổi đầu của lớp (điện thoại)',390,844,phone('kg','Chấm BTVN buổi trước',SUB1,body,back=True))
def gv08_pc(vang_giao=False,vang_cham=False,conflict=False):
    rows=''
    for r,(n,sel,sc) in enumerate(SEL8V if vang_giao else (SEL8C if conflict else SEL8)):
        needs=sel in('cham','chua_xong')
        nm='<b>%s</b>'%n
        if vang_giao and n=='Vũ Hải Đăng': nm+='<div style="margin-top:2px"><span class="hmt-tag">Vắng buổi giao bài</span></div>'
        rows+=('<tr data-r="%d" data-item><td>%s</td><td>%s</td><td style="text-align:center"><input class="c" data-score inputmode="numeric" maxlength="1" aria-label="Điểm BTVN, %s" data-val="%s"%s></td><td class="hmt-help" style="white-space:normal;line-height:1.4;font-size:12px"><span data-note>%s</span></td></tr>'
               %(r,nm,stbtns(sel,'row'),n,sc if sc else '','' if needs else ' disabled',NOTE_VANG if (vang_giao and n=='Vũ Hải Đăng') else NOTE8(sel)))
    table='<table class="hmt-table" style="width:100%"><thead><tr><th style="min-width:180px">Học sinh có mặt</th><th>Trạng thái BTVN</th><th style="text-align:center;min-width:80px">Điểm 1–5</th><th style="min-width:190px">Ghi chú</th></tr></thead><tbody>'+rows+'</tbody></table>'
    left=('<section class="hmt-box" style="flex:1;min-width:0;padding:0;display:flex;flex-direction:column"><div class="hmt-help" style="padding:10px 16px;margin:0;border-bottom:1px solid var(--divider)">%s. Chấm trong hạn hoàn tất của buổi này (R-GV-10).</div><div style="flex:1;overflow:auto">'%BTVN_INFO+table+'</div>'
          '<div class="hmt-help" style="padding:10px 16px;margin:0;border-top:1px solid var(--divider)">Bấm 1–5 chọn trạng thái (1 Đã chấm · 2 Làm chưa xong · 3 Không làm · 4 Nộp sau · 5 Không áp dụng), điểm nhập khi là Đã chấm hoặc Làm chưa xong. Không làm không phải điểm 0. Không tự lưu: bấm Lưu.</div></section>')
    side=('<aside class="hmt-box" style="width:300px;padding:16px;display:flex;flex-direction:column;gap:10px;align-self:flex-start"><b>Bài Nộp sau chờ cập nhật · 1</b><span class="hmt-help" style="margin:0">Cập nhật ở đây, không mở lại buổi cũ (R-GV-11).</span>'
          '<div style="border:1px solid var(--divider);border-radius:8px;padding:10px;display:flex;flex-direction:column;gap:8px" data-item><div style="display:flex;justify-content:space-between"><b style="font-size:14px">Vũ Hải Đăng</b><span class="hmt-help" style="margin:0">BTVN Buổi 3 (17/10)</span></div>'
          '<div class="seg" data-pick data-status data-aux style="grid-template-columns:1fr 1fr 1fr" role="group" aria-label="Cập nhật trạng thái">'+''.join('<button type="button" data-v="%s" data-hint="%s" aria-pressed="false">%s</button>'%(k,n,l) for k,l,n in ST[:3])+'</div>'
          '<div style="display:flex;gap:8px;align-items:center"><span class="hmt-help" style="margin:0">Điểm</span><input class="c" data-score inputmode="numeric" maxlength="1" aria-label="Điểm bài Nộp sau" disabled></div><span class="hmt-help" data-note style="margin:0">Đang là Nộp sau.</span>'
          '<button class="hmt-btn" type="button" data-save="1" data-ok="Đã cập nhật bài Nộp sau của Vũ Hải Đăng. Buổi 3 không bị mở lại.">Cập nhật</button></div></aside>')
    vcham=('<div class="hmt-box" style="padding:12px 14px;display:flex;flex-direction:column;gap:8px"><div><b>Em vắng buổi này · 1</b><div class="hmt-help" style="margin:2px 0 0">Không phải chấm ở buổi này (R-GV-11).</div></div>'
           '<div style="display:flex;justify-content:space-between;gap:8px"><b style="font-size:14px">Bùi Tuệ Minh</b>'+tag('Vắng có phép','')+'</div>'
           '<span class="hmt-help" style="margin:0">Em vắng buổi này nên chưa phải chấm. Bài của em vào Cần làm, mục Bài Nộp sau chờ cập nhật. Khi em nộp bài, chấm ở đó.</span>'
           '<button class="hmt-btn" type="button" data-toast="Chuyển sang: Cần làm (màn GV-12).">Mở Cần làm</button></div>') if vang_cham else ''
    side=side.replace('<aside class="hmt-box" style="width:300px;padding:16px;display:flex;flex-direction:column;gap:10px;align-self:flex-start">','<div style="width:300px;display:flex;flex-direction:column;gap:12px;align-self:flex-start;flex:none">'+vcham+'<aside class="hmt-box" style="width:300px;padding:16px;display:flex;flex-direction:column;gap:10px;box-sizing:border-box">',1)+'</div>' if vang_cham else side
    head=DIRTY+'<b class="hmt-num" data-stcount>Có trạng thái %s/3</b><button class="hmt-btn hmt-btn-primary" type="button" data-save="1"'%('3' if (vang_giao or conflict) else '2')+(' data-cfsave="1"' if conflict else '')+' data-ok="Đã lưu cả bảng trạng thái BTVN.">Lưu</button>'
    crumb='Hôm nay › <button type="button" data-nav="Về các bước của buổi (màn GV-04)." style="border:0;background:none;padding:0;font:inherit;color:inherit;text-decoration:underline;cursor:pointer">Buổi dạy</button> › Chấm BTVN buổi trước'
    h=pcshell('Hôm nay',crumb,'Chấm BTVN buổi trước · '+SUB[:SUB.index(' · 24/10')]+'','<div style="display:flex;gap:16px;align-items:flex-start">'+left+side+'</div>',dlg=roi(460)+(cf_dlg(460) if conflict else ''),extra_head=head).replace('class="kg"','class="k14"',1)
    t='GV-08 · Chấm BTVN buổi trước%s (laptop)'%(' · hai người cùng sửa một ô' if conflict else (' · em vắng buổi giao bài' if vang_giao else (' · em vắng buổi chấm' if vang_cham else '')))
    return PP('k14',t,1440,900,h,cfextra(CF8PC) if conflict else '')

def build():
    F={}
    F['GV05_dt']=gv05_dt();F['GV05_pc']=gv05_pc();F['GV05_xung_dot_dt']=gv05_dt(conflict=True);F['GV05_xung_dot_pc']=gv05_pc(conflict=True);F['GV05_done_dt']=gv05_dt(True);F['GV05_chua_chot']=gv05_chua_chot()
    F['GV05_tai']=statescreen('GV-05','Điểm danh','tai');F['GV05_quyen']=statescreen('GV-05','Điểm danh','quyen')
    F['GV06_dt']=gv06_dt();F['GV06_pc']=gv06_pc();F['GV06_trong']=gv06_dt(True)
    F['GV06_thieu_btvn_dt']=gv06_dt(thieu_btvn=True);F['GV06_sau_cham_dt']=gv06_dt(sau_cham=True);F['GV06_sau_cham_pc']=gv06_pc(True)
    F['GV06_tai']=statescreen('GV-06','Nội dung buổi và BTVN','tai');F['GV06_quyen']=statescreen('GV-06','Nội dung buổi và BTVN','quyen')
    F['GV07_dt']=gv07_dt();F['GV07_vang_dt']=gv07_dt(True);F['GV07_pc']=gv07_pc();F['GV07_xung_dot_dt']=gv07_dt(conflict=True);F['GV07_xung_dot_pc']=gv07_pc(conflict=True);F['GV07_chua_dd_pc']=gv07_pc(chua_dd=True);F['GV07_trong']=gv07_trong()
    F['GV07_chua_dd_dt']=gv07_chua_dd();F['GV07_tai']=statescreen('GV-07','Chấm nhận xét','tai');F['GV07_quyen']=statescreen('GV-07','Chấm nhận xét','quyen')
    F['GV08_dt']=gv08_dt();F['GV08_vang_giao_dt']=gv08_dt(True);F['GV08_dau_lop']=gv08_dau_lop();F['GV08_pc']=gv08_pc();F['GV08_xung_dot_dt']=gv08_dt(conflict=True);F['GV08_xung_dot_pc']=gv08_pc(conflict=True);F['GV08_vang_giao_pc']=gv08_pc(vang_giao=True);F['GV08_vang_cham_pc']=gv08_pc(vang_cham=True);F['GV08_trong']=gv08_trong()
    F['GV08_tai']=statescreen('GV-08','Chấm BTVN buổi trước','tai');F['GV08_quyen']=statescreen('GV-08','Chấm BTVN buổi trước','quyen')
    return F
if __name__=='__main__':
    for k,v in build().items(): open(K.OUT+k+'.dc.html','w',encoding='utf-8').write(v)
    print('ok',len(build()))
