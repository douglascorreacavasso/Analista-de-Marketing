"""Verifica renderização ECharts real no navegador sem rede."""
from pathlib import Path
from datetime import date,timedelta
from app.dashboard_html import exportar
from playwright.sync_api import sync_playwright
import shutil
def main():
    dest=Path("evidencias-echarts");dest.mkdir(exist_ok=True)
    rows=[dict(dia=(date(2026,1,1)+timedelta(days=i)).isoformat(),impressoes=1000+i*10,cliques=80+i*3,conversoes=10+i%5) for i in range(30)]
    f=dest/"dashboard-sintetico.html"
    assert exportar(f,rows,"DEMONSTRAÇÃO SINTÉTICA — Dashboard")=="ECharts offline"
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"),args=["--no-sandbox"])
        context=browser.new_context(viewport={"width":1440,"height":1000},offline=True)
        page=context.new_page();errors=[];remote=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("request",lambda r:remote.append(r.url) if r.url.startswith(("https:","http:")) else None)
        page.goto(f.resolve().as_uri())
        page.wait_for_function("window.echarts && echarts.getInstanceByDom(document.getElementById('chart'))")
        assert page.evaluate("echarts.getInstanceByDom(document.getElementById('chart')).getOption().series.length")==3
        assert page.locator("#chart canvas").count()>0
        assert not errors,errors
        assert not remote,remote
        page.screenshot(path=str(dest/"dashboard-real.png"),full_page=True)
        browser.close()
    print("ECharts: gráfico real renderizado offline; três séries; zero erros e zero requisições HTTP.")
if __name__=="__main__":main()
