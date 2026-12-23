"""Laczenie z siecia; gdy sie nie uda, robot tworzy wlasna."""
import asyncio
import network
import config as C
import settings


class Wifi:
    def __init__(self):
        network.country(C.COUNTRY)
        network.hostname(C.HOSTNAME)
        self.sta = network.WLAN(network.STA_IF)
        self.ap = network.WLAN(network.AP_IF)
        self.mode = "starting"      # starting, connecting, station, access_point
        self.pending = None
        self.error = None

    def request(self, ssid, password):
        self.pending = (ssid, password)
        self.error = None

    def info(self):
        on = self.mode == "station"
        ap = self.mode == "access_point"
        ip = self.sta.ifconfig()[0] if on else self.ap.ifconfig()[0] if ap else None
        return {"mode": self.mode, "ssid": self.ssid if on else C.AP_SSID if ap else None, "ip": ip, "saved_ssid": settings.data["ssid"], "last_error": self.error}

    async def join(self, ssid, password):
        self.mode = "connecting"
        self.ap.active(False)
        self.sta.active(False)
        await asyncio.sleep_ms(200)
        self.sta.active(True)
        try:
            if password:
                self.sta.connect(ssid, password)
            else:
                self.sta.connect(ssid)
        except OSError:
            return False
        for _ in range(100):        # do 20 s
            await asyncio.sleep_ms(200)
            if self.sta.isconnected():
                self.ssid = ssid
                self.mode = "station"
                return True
            if self.sta.status() < 0:       # zle haslo albo brak sieci
                break
        self.sta.disconnect()
        return False

    async def join_saved(self):
        d = settings.data
        if d["ssid"]:
            for _ in range(2):
                if await self.join(d["ssid"], d["password"]):
                    return
        self.sta.active(False)
        self.ap.config(ssid=C.AP_SSID, password=C.AP_PASSWORD)
        self.ap.active(True)
        self.mode = "access_point"

    async def run(self):
        await self.join_saved()
        lost = idle = 0
        while True:
            await asyncio.sleep_ms(1000)    # odpowiedz HTTP zdazy wyjsc przed zmiana sieci
            if self.pending:
                (ssid, password), self.pending = self.pending, None
                if await self.join(ssid, password):
                    settings.save(ssid=ssid, password=password)
                else:                       # wracamy do poprzedniej sieci, stara zostaje zapisana
                    self.error = "nie udalo sie polaczyc z " + ssid
                    await self.join_saved()
                lost = idle = 0
            elif self.mode == "station":
                lost = 0 if self.sta.isconnected() else lost + 1
                if lost >= 5:
                    lost = 0
                    await self.join_saved()
            elif settings.data["ssid"]:     # wlasna siec i nikt nie korzysta: co 2 min probuj zapisanej
                idle = 0 if self.ap.status("stations") else idle + 1
                if idle >= 120:
                    idle = 0
                    await self.join_saved()
