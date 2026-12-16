import os,sys,time,json,subprocess,platform,logging
import psutil
HERE=getattr(sys,"_MEIPASS",os.path.dirname(os.path.abspath(__file__)))
def ps(cmd):
    try:
        r=subprocess.run(["powershell","-NoProfile","-Command",cmd+" | ConvertTo-Json -Compress"],capture_output=True,text=True,timeout=30,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        d=json.loads(r.stdout or "[]"); return d if isinstance(d,list) else [d]
    except Exception: logging.exception("powershell"); return []
class Sensors:
    def __init__(s):
        s.pc=None; s.error=""; s.prev=None; psutil.cpu_percent(); psutil.cpu_percent(percpu=True)
        try:
            lib=os.path.join(HERE,"lhm"); sys.path.append(lib)
            import clr
            clr.AddReference(os.path.join(lib,"LibreHardwareMonitorLib.dll"))
            from LibreHardwareMonitor.Hardware import Computer
            s.pc=Computer()
            for n in ("Cpu","Gpu","Memory","Motherboard","Storage","Controller"): setattr(s.pc,f"Is{n}Enabled",True)
            s.pc.Open()
        except Exception as e: s.pc=None; s.error=str(e); logging.exception("sensor library")
    def walk(s,h,out):
        try:
            h.Update()
            for x in h.Sensors:
                if x.Value is not None: out.append((str(h.HardwareType),str(h.Name),str(x.SensorType),str(x.Name),float(x.Value),str(x.Identifier)))
            for sub in h.SubHardware: s.walk(sub,out)
        except Exception: logging.exception("sensor read")
    def read(s):
        rows=[]
        if s.pc:
            for h in s.pc.Hardware: s.walk(h,rows)
        now=time.monotonic(); disk=psutil.disk_io_counters(perdisk=True) or {}; net=psutil.net_io_counters()
        rates={}; up=down=0
        if s.prev:
            t,d0,n0=s.prev; dt=max(now-t,.1)
            for k,v in disk.items():
                if k in d0: rates[k]=((v.read_bytes-d0[k].read_bytes)/dt,(v.write_bytes-d0[k].write_bytes)/dt)
            up=(net.bytes_sent-n0.bytes_sent)/dt; down=(net.bytes_recv-n0.bytes_recv)/dt
        s.prev=(now,disk,net); vols=[]
        for p in psutil.disk_partitions():
            try: u=psutil.disk_usage(p.mountpoint); vols.append((p.mountpoint,u.total,u.used,u.percent))
            except OSError: pass
        def pick(hw,kind,*names):
            for n in names:
                for r in rows:
                    if r[0].startswith(hw) and r[2]==kind and n in r[3]: return r[4]
        m=psutil.virtual_memory(); used=pick("Gpu","SmallData","GPU Memory Used"); total=pick("Gpu","SmallData","GPU Memory Total")
        return {"rows":rows,"rates":rates,"vols":vols,"cores":psutil.cpu_percent(percpu=True),"mem":m,"vram":(used,total),
          "v":{"CPU load":psutil.cpu_percent(),"RAM load":m.percent,"GPU load":pick("Gpu","Load","GPU Core","D3D 3D"),
          "VRAM load":used/total*100 if used is not None and total else None,
          "CPU temp":pick("Cpu","Temperature","Package","Tctl","Core"),"GPU temp":pick("Gpu","Temperature","GPU Core"),
          "Disk read":sum(r for r,w in rates.values()),"Disk write":sum(w for r,w in rates.values()),"Upload":up,"Download":down}}
def health():
    q=("Get-PhysicalDisk | ForEach-Object { $c=$_ | Get-StorageReliabilityCounter; [pscustomobject]@{Name=$_.FriendlyName;Type=[string]$_.MediaType;"
       "Bus=[string]$_.BusType;Size=$_.Size;Health=[string]$_.HealthStatus;Temp=$c.Temperature;Wear=$c.Wear;Hours=$c.PowerOnHours;ReadErr=$c.ReadErrorsUncorrected;WriteErr=$c.WriteErrorsUncorrected} }")
    return ps(q)
def info():
    out=[("Windows",platform.platform()),("Processor",platform.processor())]
    for label,cls,field in (("CPU","Win32_Processor","Name"),("Max clock MHz","Win32_Processor","MaxClockSpeed"),("GPU","Win32_VideoController","Name"),
        ("Motherboard","Win32_BaseBoard","Product"),("BIOS","Win32_BIOS","SMBIOSBIOSVersion"),("RAM module bytes","Win32_PhysicalMemory","Capacity"),
        ("RAM speed MHz","Win32_PhysicalMemory","Speed"),("Network adapter","Win32_NetworkAdapter -Filter 'PhysicalAdapter=True'","Name")):
        vals=ps(f"Get-CimInstance {cls} | Select-Object {field}")
        out.append((label,", ".join(str(x.get(field)) for x in vals if x.get(field)) or "Unavailable"))
    return out
