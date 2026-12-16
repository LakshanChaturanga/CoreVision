import sys,os,time,math,random,logging,collections
from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *
import sensors as S
BRAND="COREVISION\nDEEP ANALYZER\nA NeatStudio Product\nCreated by Lakshan Chaturanga"
RATE=("Disk read","Disk write","Upload","Download")
cfg=None
def temp(c): return f"{c*9/5+32:.0f} °F" if cfg.value("f",False,bool) else f"{c:.0f} °C"
def fmt(k,v):
    if v is None: return "Unavailable"
    if "temp" in k: return temp(v)
    return f"{v/1048576:.1f} MB/s" if k in RATE else f"{v:.0f}%"
def shade(k,v):
    if v is None: return QColor("#5b6280")
    if "temp" in k:
        hot=cfg.value("limit "+k,90 if k=="CPU temp" else 85,int)
        return QColor("#ff3b55" if v>=hot else "#ff9d3b" if v>=hot-12 else "#b46bff" if v>=hot-25 else "#2fd8ff" if v>=40 else "#a9e8ff")
    return QColor("#ff3b55" if v>=90 else "#b46bff" if v>=70 else "#2fd8ff")
class Gauge(QWidget):
    def __init__(s,key):
        super().__init__(); s.key=key; s.value=None; s.shown=0; s.name=""; s.phase=0; s.sub=''; s.setMinimumSize(210,210)
    def step(s):
        d=(s.value or 0)-s.shown
        if abs(d)<.1 and "temp" not in s.key: return
        s.shown+=d*.2
        if not cfg.value("calm",False,bool): s.phase+=.05
        s.update()
    def paintEvent(s,e):
        p=QPainter(s); p.setRenderHint(QPainter.Antialiasing); w,h=s.width(),s.height()
        panel(p,s)
        d=min(w,h)-55; r=QRectF((w-d)/2,30,d,d); col=shade(s.key,s.value)
        p.setBrush(Qt.NoBrush); p.setPen(QPen(QColor("#222845"),10,Qt.SolidLine,Qt.RoundCap)); p.drawArc(r,225*16,-270*16)
        span=-int(270*16*max(0,min(100,s.shown))/100)
        glow=QColor(col); glow.setAlpha(60); p.setPen(QPen(glow,18,Qt.SolidLine,Qt.RoundCap)); p.drawArc(r,225*16,span)
        p.setPen(QPen(col,9,Qt.SolidLine,Qt.RoundCap)); p.drawArc(r,225*16,span)
        p.setPen(QColor("#eef1ff")); f=p.font(); f.setPixelSize(13); p.setFont(f)
        p.drawText(QRectF(0,8,w,20),Qt.AlignCenter,s.key.upper())
        f.setPixelSize(30 if s.value is not None else 14); p.setFont(f); p.drawText(r,Qt.AlignCenter,fmt(s.key,s.value))
        f.setPixelSize(12); p.setFont(f); p.setPen(QColor("#8f98c4")); p.drawText(QRectF(0,h-28,w,18),Qt.AlignCenter,s.sub)
        if "temp" not in s.key or s.value is None: return
        c=r.center()+QPointF(0,d*.27); p.setPen(QPen(col,2))
        if s.value<40:
            for i in range(6):
                l=QLineF.fromPolar(11,i*60+s.phase*20).translated(c); p.drawLine(l)
            for i in range(14):
                p.drawEllipse(QPointF((i*47)%w,(i*31+s.phase*30)%h),1,1)
        elif col.name() in("#ff9d3b","#ff3b55"):
            pulse=1+.15*math.sin(s.phase*(8 if col.name()=="#ff3b55" else 3))
            p.drawEllipse(c,6*pulse,6*pulse)
            for i in range(8): p.drawLine(QLineF.fromPolar(14*pulse,i*45).p2()+c,QLineF.fromPolar(9,i*45).p2()+c)
def panel(p,w):
    r=QRectF(3,3,w.width()-6,w.height()-6)
    bg=QLinearGradient(r.topLeft(),r.bottomRight()); bg.setColorAt(0,QColor("#151b38")); bg.setColorAt(1,QColor("#0c1022"))
    edge=QLinearGradient(r.topLeft(),r.bottomRight()); edge.setColorAt(0,QColor("#2fd8ff")); edge.setColorAt(.5,QColor("#242b52")); edge.setColorAt(1,QColor("#9b4dff"))
    p.setBrush(bg); p.setPen(QPen(QBrush(edge),1.2)); p.drawRoundedRect(r,18,18)
class Info(QWidget):
    def __init__(s,title): super().__init__(); s.title=title; s.rows=[]; s.set([("Reading…",None,"")])
    def set(s,rows):
        if rows==s.rows: return
        s.rows=rows; s.setMinimumHeight(56+sum(52 if r[1] is not None else 40 for r in rows)); s.update()
    def paintEvent(s,e):
        p=QPainter(s); p.setRenderHint(QPainter.Antialiasing); panel(p,s); w=s.width()-40
        f=p.font(); f.setPixelSize(14); f.setBold(True); p.setFont(f); p.setPen(QColor("#2fd8ff")); p.drawText(20,30,s.title)
        f.setBold(False); f.setPixelSize(12); p.setFont(f); y=46
        for label,pc,detail in s.rows:
            p.setPen(QColor("#8f98c4")); p.drawText(QRectF(20,y,w,18),Qt.AlignLeft,label)
            if pc is None:
                p.setPen(QColor("#eef1ff")); p.drawText(QRectF(20,y+17,w,18),Qt.AlignLeft,p.fontMetrics().elidedText(detail,Qt.ElideRight,w)); y+=40; continue
            p.setPen(QColor("#eef1ff")); p.drawText(QRectF(20,y,w,18),Qt.AlignRight,f"{pc:.0f}%")
            p.setPen(Qt.NoPen); p.setBrush(QColor("#232a50")); p.drawRoundedRect(QRectF(20,y+21,w,7),3,3)
            g=QLinearGradient(20,0,20+w,0); g.setColorAt(0,QColor("#2fd8ff")); g.setColorAt(1,QColor("#ff3b8d" if pc>=90 else "#9b4dff"))
            p.setBrush(g); p.drawRoundedRect(QRectF(20,y+21,max(7,w*min(pc,100)/100),7),3,3)
            p.setPen(QColor("#8f98c4")); p.drawText(QRectF(20,y+31,w,18),Qt.AlignLeft,detail); y+=52
class Graph(QWidget):
    def __init__(s,app,key): super().__init__(); s.app,s.key=app,key; s.setMinimumHeight(110)
    def paintEvent(s,e):
        p=QPainter(s); p.setRenderHint(QPainter.Antialiasing); p.fillRect(s.rect(),QColor("#111529"))
        now=time.monotonic(); span=s.app.span
        data=[(t,v) for t,v in s.app.history[s.key] if now-t<=span]
        vals=[v for t,v in data if v is not None]
        top=max(vals+[1]) if s.key in RATE else 100
        p.setPen(QColor("#eef1ff")); p.drawText(10,18,f"{s.key}: {fmt(s.key,data[-1][1] if data else None)}")
        p.setPen(QPen(QColor("#2fd8ff"),2)); prev=None
        for t,v in data:
            q=None if v is None else QPointF(s.width()*(1-(now-t)/span),s.height()-4-(s.height()-30)*min(1,v/top))
            if q and prev: p.drawLine(prev,q)
            prev=q
class Worker(QThread):
    sample=Signal(object); disks=Signal(object); info=Signal(object)
    def run(s):
        src=S.Sensors(); s.info.emit(S.info()+[("Sensor library","Loaded" if src.pc else "Unavailable: "+src.error)]); last=0
        while not s.isInterruptionRequested():
            try:
                s.sample.emit(src.read())
                if time.monotonic()-last>60: s.disks.emit(S.health()); last=time.monotonic()
            except Exception: logging.exception("sample")
            for _ in range(int(cfg.value("interval",2,int)*10)):
                if s.isInterruptionRequested(): break
                s.msleep(100)
        if src.pc: src.pc.Close()
def table(heads):
    t=QTableWidget(0,len(heads)); t.setHorizontalHeaderLabels(heads); t.verticalHeader().hide()
    t.setEditTriggers(QAbstractItemView.NoEditTriggers); t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); return t
def fill(t,rows):
    t.setRowCount(len(rows))
    for i,row in enumerate(rows):
        for j,x in enumerate(row): t.setItem(i,j,QTableWidgetItem("Unavailable" if x is None or x=="" else str(x)))
class Main(QMainWindow):
    def __init__(s,icon):
        super().__init__(); s.setWindowTitle("CoreVision"); s.setWindowIcon(icon); s.resize(1100,760)
        s.history=collections.defaultdict(lambda:collections.deque(maxlen=3600)); s.span=60; s.minmax={}; s.active=set(); s.got=False; s.quitting=False
        tabs=QTabWidget(); s.setCentralWidget(tabs)
        def page(name):
            w=QWidget(); a=QScrollArea(); a.setWidgetResizable(True); a.setWidget(w); tabs.addTab(a,name); return QVBoxLayout(w)
        l=page("Dashboard"); logo=QLabel(); logo.setPixmap(icon.pixmap(72,72)); l.addWidget(logo); l.addWidget(QLabel("<h1 style='margin:0'>COREVISION</h1>DEEP ANALYZER · A NeatStudio Product"))
        g=QGridLayout(); l.addLayout(g); s.gauges=[]
        for i,k in enumerate(("CPU load","GPU load","RAM load","VRAM load","CPU temp","GPU temp")):
            x=Gauge(k); s.gauges.append(x); g.addWidget(x,i//3,i%3)
        row=QHBoxLayout(); l.addLayout(row); s.memory=Info("MEMORY"); s.drives=Info("STORAGE"); s.system=Info("SYSTEM")
        for x in (s.memory,s.drives,s.system): row.addWidget(x,1,Qt.AlignTop)
        s.summary=QLabel(); s.summary.setWordWrap(True); l.addWidget(s.summary); l.addStretch()
        l=page("Sensors"); s.sensors=table(["Hardware","Sensor","Type","Now","Min","Max"]); l.addWidget(s.sensors)
        l=page("Storage"); s.vols=table(["Drive","Total","Used","Free"]); s.io=table(["Disk","Read","Write","State"])
        s.health=table(["Model","Type","Health","Temp","Wear %","Power-on h","Read errors","Write errors"])
        for t in (s.vols,s.io,s.health): l.addWidget(t)
        l.addWidget(QLabel("SMART data cannot predict every drive failure. Keep backups."))
        l=page("Graphs"); c=QComboBox(); c.addItems(["60 seconds","5 minutes","15 minutes","1 hour"])
        c.currentIndexChanged.connect(lambda i:setattr(s,"span",(60,300,900,3600)[i])); l.addWidget(c)
        s.graphs=[Graph(s,k) for k in ("CPU load","GPU load","RAM load","CPU temp","GPU temp",*RATE)]
        for x in s.graphs: l.addWidget(x)
        l=page("Hardware"); s.hw=table(["Item","Details"]); l.addWidget(s.hw)
        l=page("Alerts"); s.alerts=QListWidget(); l.addWidget(s.alerts)
        l=page("Settings"); f=QFormLayout(); l.addLayout(f)
        def check(name,key,default=False):
            b=QCheckBox(); b.setChecked(cfg.value(key,default,bool)); b.toggled.connect(lambda v:cfg.setValue(key,v)); f.addRow(name,b)
        def number(name,key,default,lo,hi):
            b=QSpinBox(); b.setRange(lo,hi); b.setValue(cfg.value(key,default,int)); b.valueChanged.connect(lambda v:cfg.setValue(key,v)); f.addRow(name,b)
        check("Fahrenheit","f"); check("Reduced motion","calm"); check("Notifications","notify",True); check("Close to tray","tray",True)
        number("Refresh seconds","interval",2,1,10); number("CPU alert °C","limit CPU temp",90,50,110)
        number("GPU alert °C","limit GPU temp",85,50,110); number("RAM alert %","limit RAM load",90,50,100)
        l.addStretch()
        about=QLabel(BRAND+"\nVersion 1.0"); about.setAlignment(Qt.AlignCenter); al=page("About"); big=QLabel(); big.setPixmap(icon.pixmap(220,220)); big.setAlignment(Qt.AlignCenter); al.addWidget(big); al.addWidget(about)
        s.tray=QSystemTrayIcon(icon,s); m=QMenu(); m.addAction("Open CoreVision",s.showNormal); m.addAction("Exit",s.leave); s.tray.setContextMenu(m)
        s.tray.activated.connect(lambda r:r!=QSystemTrayIcon.Context and s.showNormal()); s.tray.show()
        s.anim=QTimer(s,interval=40,timeout=lambda:s.isVisible() and [x.step() for x in s.gauges]); s.anim.start()
        s.worker=Worker(); s.worker.sample.connect(s.update_); s.worker.disks.connect(s.show_disks)
        s.worker.info.connect(s.show_info); s.worker.start()
    def alert(s,key,on,text):
        if not on: s.active.discard(key); return
        if key in s.active: return
        s.active.add(key); s.alerts.insertItem(0,time.strftime("%H:%M:%S  ")+text)
        if cfg.value("notify",True,bool): s.tray.showMessage("CoreVision",text,QSystemTrayIcon.Warning)
    def update_(s,d):
        s.got=True; v=d["v"]; now=time.monotonic()
        for k,x in v.items(): s.history[k].append((now,x))
        for g in s.gauges: g.value=v[g.key]
        for k in ("CPU temp","GPU temp","RAM load"):
            x=v[k]; lim=cfg.value("limit "+k,85 if k=="GPU temp" else 90,int)
            s.alert(k,x is not None and (x>=lim or (k in s.active and x>lim-3)),f"{k} is high: {fmt(k,x)}")
        m=d["mem"]
        G=2**30; used,total=d["vram"]
        ram=f"{(m.total-m.available)/G:.1f} / {m.total/G:.1f} GB"
        video=f"{used/1024:.1f} / {total/1024:.1f} GB" if used is not None and total else ""
        rows=[("RAM",m.percent,f"{ram} used · {m.available/G:.1f} GB free")]
        rows.append(("Video memory",used/total*100,f"{video} used · {(total-used)/1024:.1f} GB free") if video else ("Video memory",None,"Unavailable"))
        s.memory.set(rows)
        s.drives.set([(n,p,f"{u/G:.0f} of {t/G:.0f} GB used · {(t-u)/G:.0f} GB free") for n,t,u,p in d["vols"]] or [("Drives",None,"Unavailable")])
        def clock(hw):
            a=[r[4] for r in d["rows"] if r[0].startswith(hw) and r[2]=="Clock" and "Core" in r[3]]
            return f"{max(a)/1000:.2f} GHz" if a else ""
        subs={"CPU load":clock("Cpu"),"GPU load":clock("Gpu"),"RAM load":ram,"VRAM load":video}
        for g in s.gauges: g.sub=subs.get(g.key,""); g.update()
        s.summary.setText("CORE LOAD   "+"  ".join(f"{c:.0f}%" for c in d["cores"]))
        out=[]
        for hw,name,kind,sensor,x,uid in d["rows"]:
            lo,hi=s.minmax.get(uid,(x,x)); lo,hi=min(lo,x),max(hi,x); s.minmax[uid]=(lo,hi)
            unit={"Temperature":"","Load":" %","Clock":" MHz","Voltage":" V","Fan":" RPM","Power":" W","Data":" GB","SmallData":" MB"}.get(kind,"")
            show=temp if kind=="Temperature" else lambda n:f"{n:.2f}{unit}"
            out.append((name,sensor,kind,show(x),show(lo),show(hi)))
        if s.sensors.isVisible(): fill(s.sensors,out or [("Unavailable",)*6])
        fill(s.vols,[(n,f"{t/1e9:.0f} GB",f"{p:.0f}%",f"{(t-u)/1e9:.0f} GB") for n,t,u,p in d["vols"]])
        fill(s.io,[(k,fmt("Disk read",r),fmt("Disk write",w),"ACTIVE" if r+w>2e7 else "READING" if r>max(w,1e4) else "WRITING" if w>1e4 else "IDLE") for k,(r,w) in d["rates"].items()])
        for x in s.graphs:
            if x.isVisible(): x.update()
        s.tray.setToolTip(f"CoreVision\nCPU {fmt('CPU load',v['CPU load'])} · {fmt('CPU temp',v['CPU temp'])}")
    def show_info(s,rows):
        fill(s.hw,rows); d=dict(rows)
        s.system.set([(k,None,d.get(k,"Unavailable")) for k in ("CPU","GPU","Motherboard","BIOS","Windows")])
    def show_disks(s,disks):
        rows=[]
        for d in disks:
            h={"Healthy":"HEALTHY","Warning":"WARNING","Unhealthy":"CRITICAL"}.get(d.get("Health"),"UNKNOWN")
            t=d.get("Temp"); rows.append((d.get("Name"),f"{d.get('Type')} {d.get('Bus')}",h,temp(t) if t else None,d.get("Wear"),d.get("Hours"),d.get("ReadErr"),d.get("WriteErr")))
            s.alert("disk "+str(d.get("Name")),h in("WARNING","CRITICAL"),f"{d.get('Name')}: {h}")
        fill(s.health,rows or [("Unavailable",)*8])
    def closeEvent(s,e):
        if not s.quitting and cfg.value("tray",True,bool) and s.tray.isSystemTrayAvailable(): e.ignore(); s.hide()
        else: e.accept(); s.leave()
    def leave(s):
        s.quitting=True; s.worker.requestInterruption(); s.worker.wait(40000); s.tray.hide(); QApplication.quit()
QSS="""QLabel{background:transparent}QWidget{background:#070a15;color:#e8ecff;font:13px 'Segoe UI'}QScrollArea,QTabWidget::pane{border:0}
QTabBar::tab{padding:9px 18px;margin:8px 3px;border-radius:16px;color:#8a92b8;border:1px solid transparent}QTabBar::tab:selected{color:white;border-color:#2fd8ff;background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #123456,stop:1 #35205c)}
QTableWidget,QListWidget{background:#111529;border:1px solid #222845;border-radius:10px;gridline-color:#1c2140}
QHeaderView::section{background:#171c36;border:0;padding:7px}QComboBox,QSpinBox{background:#171c36;border:1px solid #2b3260;border-radius:7px;padding:5px}"""
if __name__=="__main__":
    app=QApplication(sys.argv); app.setStyle("Fusion"); app.setStyleSheet(QSS); app.setQuitOnLastWindowClosed(False)
    cfg=QSettings("NeatStudio","CoreVision")
    logdir=QStandardPaths.writableLocation(QStandardPaths.TempLocation)
    logging.basicConfig(filename=os.path.join(logdir,"corevision.log"),level=logging.ERROR)
    sys.excepthook=lambda *a:logging.error("crash",exc_info=a)
    icon=QIcon(os.path.join(S.HERE,"icon.ico")); test="--selftest" in sys.argv
    splash=QSplashScreen(QPixmap(os.path.join(S.HERE,"splash.png"))); splash.show(); app.processEvents()
    w=Main(icon); w.show(); splash.finish(w)
    if test:
        def done():
            if w.got:
                w.grab().save("shot.png"); open("selftest.ok","w").write("ok"); w.leave()
        QTimer(w,interval=1000,timeout=done).start(); QTimer.singleShot(60000,lambda:app.exit(1))
    sys.exit(app.exec())
