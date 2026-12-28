from pathlib import Path
import streamlit as st,streamlit.components.v1 as components
import base64,io,zipfile,traceback
from concurrent.futures import ThreadPoolExecutor
import numpy as np,pandas as pd,plotly.express as px
from engine import run
root=Path(__file__).parent
st.set_page_config(page_title='BioSense Rescue',layout='wide')
S=st.session_state
lang=st.sidebar.radio('Dil / Language / Язык',['AZ','EN','RU'],horizontal=True)
def tr(a,b,c):return [a,b,c][['AZ','EN','RU'].index(lang)]
st.markdown("""<style>.block-container{padding-top:2rem;max-width:1160px}.hero{background:linear-gradient(110deg,#102b42,#00665e);border-radius:20px;padding:26px 32px;color:white;margin-bottom:18px}.hero b{font-size:35px;letter-spacing:-1px}.hero small{color:#8aead6;letter-spacing:2px}div[data-testid="stMetric"]{border:1px solid #8ba6ac55;border-radius:15px;padding:12px}</style>""",unsafe_allow_html=True)
st.markdown('<div class="hero"><small>BIOSENSE   /   COMPUTER VISION LAB</small><br><b>BioSense Rescue</b><br>'+tr('Videoda zəif hərəkətlərin təhlili','Subtle motion in video','Анализ слабых движений на видео')+'</div>',unsafe_allow_html=True)
st.sidebar.markdown('**Etibar Vəzirov** · BioSense')
st.sidebar.warning(tr('Tədqiqat prototipi. Tibbi qərar və həyat əlamətlərinin təsdiqi üçün istifadə etməyin.','Research prototype. Do not use for medical decisions or confirmation of life.','Исследовательский прототип. Не используйте для медицинских решений или подтверждения признаков жизни.'))
with st.sidebar.expander(tr('Layihə və nəticələr','Project & evidence','Проект и результаты')):
 st.write(tr('Məqsəd axtarış robotunun videosunda zəif hərəkətləri operatora göstərməkdir. Bir sinə videosunda sabit və LR-ASPP sahələri 19,93 dövr/dəq göstərdi. Vizual sayım 22 idi. Sənaye və sahə sınaqları aparılmayıb.','The goal is to highlight subtle motion in rescue robot footage. One chest clip yielded 19.93 cycles/min with both fixed and LR-ASPP regions vs 22 visually counted. No field validation.','Цель — показать слабые движения в видео спасательного робота. На одном видео фиксированная область и LR-ASPP дали 19,93 цикла/мин, визуальный подсчёт — 22. Полевых испытаний нет.'))
 st.caption(tr('Bu versiya MediaPipe və 480×270 təsvir istifadə edir. Nəticələr Colab-dan fərqlənə bilər.','This version uses MediaPipe and 480×270 frames. Results may differ from Colab.','Здесь используются MediaPipe и кадры 480×270. Результаты могут отличаться от Colab.'))
@st.cache_resource
def pool():return ThreadPoolExecutor(max_workers=2)
def begin(data,hand,box=None,preview_only=False):
 if data is not S.get('original'):
    S.pop('still',None)
 S.original=data;S.source_id=(hand,src)
 S.rev=S.get('rev',0)+1
 S.selected=box
 S.progress=[1];S.pop('result',None);S.job=pool().submit(run,data,hand,S.progress,box,preview_only)
 st.rerun()
@st.fragment(run_every=1)
def monitor():
 if S.job.done():
    job=S.pop('job')
    try:
        res=job.result()
        S.still=res['image']
        if 'video' in res:S.result=res
    except Exception as ex:
        traceback.print_exc();S.error=str(ex)[:90]
    st.rerun()
 st.progress(S.progress[0],text=tr('Analiz gedir. Səhifəni açıq saxlayın.','Analyzing. Keep this page open.','Идёт анализ. Оставьте страницу открытой.'))
if 'error' in S:st.error(tr('Çəkilişi, işığı, müddəti və sabit fonu yoxlayın.','Check the recording, lighting, duration and background.','Проверьте запись, освещение, длительность и фон.')+' '+S.pop('error'))
modes=tr(['Sinə ritmi','Əl hərəkəti'],['Chest rhythm','Hand motion'],['Ритм грудной клетки','Движение руки'])
sources=tr(['Demo','Kamera','Fayl'],['Demo','Camera','Upload'],['Демо','Камера','Файл'])
a,b=st.columns(2)
hand=a.radio(tr('Rejim','Mode','Режим'),[False,True],format_func=lambda i:modes[i],horizontal=True,key='mode_choice')
src=b.radio(tr('Mənbə','Source','Источник'),[0,1,2],format_func=lambda i:sources[i],horizontal=True,key='source_choice')
seconds=18 if hand else 35
manual=st.toggle(tr('Sahəni əl ilə seç','Manual ROI selection','Выбрать область вручную'),key='manual')
if 'job' in S:
 monitor();st.stop()
if manual:
 st.caption(tr('İlk analiz kadrında sahəni siçan və ya barmaqla çəkin. Hərəkət boyunca seçilən hissə çərçivədə qalsın.','Drag across the first analysis frame. Keep the moving feature inside the rectangle.','Выделите область на первом кадре. Движение должно оставаться в рамке.'))
if src:
 st.info(tr('Kameranı sabit saxlayın. ','Keep camera steady. ','Закрепите камеру. ')+(tr('Əli aşağı mərkəzə qoyun. 9-cu saniyədə barmağı tərpədin. Yuxarı fon sabit qalsın.','Place hand near lower center. Move a finger at 9 s. Keep upper background still.','Рука внизу по центру. На 9-й секунде пошевелите пальцем. Фон сверху неподвижен.') if hand else tr('Naxışlı köynək, sinə mərkəzdə, solda sabit detallı fon. Təbii nəfəs alın.','Patterned shirt, chest centered, textured stationary background on left. Breathe naturally.','Одежда с узором, грудь в центре, слева неподвижный фактурный фон. Дышите естественно.'))+f' • {seconds} s')
 st.caption(tr('Yalnız razılıqla çəkin. Video analiz üçün tətbiqin serverinə ötürülür.','Record with consent. Video is sent to the application server.','Снимайте с согласия. Видео отправляется серверу приложения.'))
if src==1:
 try:
    import pyarrow
    from streamlit.components.v1 import component_arrow
 except (ImportError,OSError) as exc:
    traceback.print_exc()
    st.error(tr('Kamera modulu yüklənmədi. Manage app → Logs bölməsində import xətasını yoxlayın. Müvəqqəti olaraq Fayl seçin.','Camera module failed to load. Check Manage app → Logs. Upload a file for now.','Модуль камеры не загрузился. Проверьте Manage app → Logs. Используйте загрузку файла.')+' ['+str(getattr(exc,'name',None) or type(exc).__name__)+']')
    st.stop()
 cam=components.declare_component('biosense_camera',path=str(root/'camera'))
 rec=cam(seconds=seconds,labels=tr(['Kameranı aç','Çək','Ləğv et'],['Open camera','Record','Cancel'],['Камера','Запись','Отмена']),wait=tr('Ötürülür…','Uploading…','Отправка…'),error=tr('HTTPS və kamera icazəsini yoxlayın','Check HTTPS and camera permission','Проверьте HTTPS и доступ к камере'),key='camera'+str(hand))
 if rec and rec['id']!=S.get('used'+str(hand)):
    S['used'+str(hand)]=rec['id'];begin(base64.b64decode(rec['data']),hand,preview_only=manual)
else:
 file=st.file_uploader('MP4 · WEBM · MOV',type=['mp4','webm','mov']) if src else None
 if not src:
    path=root/'demo'/('hand_video_test.mp4' if hand else 'chest_video.mp4')
    with st.expander(path.name):st.video(str(path))
 if st.button(tr('Kadrı aç','Open frame','Открыть кадр') if manual else tr('Analizi başlat','Analyze','Начать анализ'),type='primary',disabled=bool(src and not file)):
    begin(file.getvalue() if file else path.read_bytes(),hand,preview_only=manual)
if S.get('source_id')!=(hand,src):st.stop()
if manual and 'still' in S:
 st.subheader(tr('Ölçmə sahəsi','Measurement region','Область измерения'))
 st.caption(tr('Son açılan kadr • Ən azı 32 × 32 px seçin. Kənarları və bir qədər fonu daxil edin.','Last opened frame • Select at least 32 × 32 px, including edges and some texture.','Последний открытый кадр • Минимум 32 × 32 px, включите контуры и текстуру.'))
 picker=components.declare_component('biosense_roi',path=str(root/'roi'))
 picked=picker(image=base64.b64encode(S.still).decode(),box=S.selected,apply=tr('Seçilmiş sahəni analiz et','Analyze selection','Анализировать область'),clear=tr('Təmizlə','Clear','Очистить'),key='roi_'+str(S.rev))
 if picked:
    begin(S.original,hand,tuple(map(int,picked['box'])))
elif not manual and 'original' in S and (S.get('selected') or 'result' not in S):
 if st.button(tr('Eyni videonu avtomatik analiz et','Auto-analyze same video','Автоанализ того же видео')):
    begin(S.original,hand)
if 'result' not in S:st.stop()
r=S.result;h=r['hand']
st.divider();st.subheader(tr('Son analiz','Last analysis','Последний анализ')+' · '+modes[h])
a,b,c=st.columns(3)
label=tr('Ən güclü hərəkət (s)','Peak motion (s)','Пик движения (с)') if h else tr('Dominant ritm (dövr/dəq)','Dominant rhythm (cycles/min)','Ритм (цикл/мин)')
v='—' if r['value'] is None else str(round(float(r['value']),2))
a.metric(label,v);b.metric('ROI',tr('Əl ilə','Manual','Вручную') if r['box'] else 'MediaPipe' if r['ai'] else tr('Sabit','Fixed','Фикс.'));c.metric(tr('Etibarlı xana','Valid cells','Ячейки'),f"{np.isfinite(r['heat']).sum()} / 144")
if not r['box'] and not r['ai']:st.warning(tr('Model sahəni tapmadı. Sabit seçimi yoxlayın.','No model detection. Check fixed region.','Модель не нашла область. Проверьте фиксированную область.'))
if r['value'] is None:st.info(tr('Aydın ritm seçilmədi.','No clear rhythm resolved.','Чёткий ритм не выделен.'))
notes=tr('Yaşıl — ölçmə sahəsi, sarı — fon.','Green — measurement, yellow — background.','Зелёный — область, жёлтый — фон.')
st.image(r['preview'],caption=notes)
if r['box']:
 st.caption(tr('Qrafik seçilmiş sahəyə, xəritə isə bütün kadra aiddir.','Signal from selected area. Map covers the full frame.','График относится к выбранной области, карта — ко всему кадру.'))
st.video(r['video'])
st.caption(tr('Solda orijinal. Sağda ','Original left. Right — ','Слева оригинал. Справа — ')+(tr('yaxın plan.','zoom.','увеличение.') if h else tr('süzülmüş hərəkətin 6× vizual simulyasiyası.','6× filtered motion simulation.','симуляция движения 6×.')))
df=pd.DataFrame({'s':r['time'],'px':r['z']})
st.plotly_chart(px.line(df,x='s',y='px',color_discrete_sequence=['#0e9b86']),use_container_width=True)
heat=r['heat'].reshape(9,16)
desc=tr('Pik hərəkət','Peak motion','Пик движения') if h else tr('20 dövr/dəq üçün amplitud','Amplitude at 20 cycles/min','Амплитуда на 20 циклах/мин')
st.plotly_chart(px.imshow(heat,color_continuous_scale='Inferno',title=desc+' (px)',x=list(range(1,17)),y=list(range(1,10))),use_container_width=True)
archive=io.BytesIO()
with zipfile.ZipFile(archive,'w') as z:
 z.writestr('signal.csv',df.to_csv(index=False));z.writestr('map.csv',pd.DataFrame(heat).to_csv(index=False))
 z.writestr('report.txt','\n'.join(['BioSense Rescue • Etibar Vəzirov',modes[h],label+' = '+v,desc+' (px)',('Manual ROI [x1,y1,x2,y2] px '+str(r['box'])) if r['box'] else 'MediaPipe' if r['ai'] else 'Fixed ROI','Research prototype • 480x270 • 10 fps']))
 z.writestr('comparison.mp4',r['video'])
st.download_button(tr('Hesabatı endir','Download report','Скачать отчёт'),archive.getvalue(),'BioSense_report.zip')
