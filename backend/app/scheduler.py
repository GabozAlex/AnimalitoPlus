import json, traceback
from sqlalchemy import text
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger

scheduler = BackgroundScheduler()


def job_scraper():
    from app.database import SessionLocal
    from app.scraper import run_scraper_parallel
    from app.models import Resultado, Auditoria, Sorteo
    from app.routes.admin import procesar_apuestas_por_resultado
    from datetime import date, timedelta

    db = SessionLocal()
    try:
        db.execute(text("SELECT pg_advisory_xact_lock(42)"))

        today = date.today()
        fechas = [today]

        for d in range(1, 8):
            past = today - timedelta(days=d)
            pendientes = db.query(Sorteo).filter(
                Sorteo.fecha == past,
                Sorteo.estado == "pendiente",
            ).first()
            if pendientes:
                fechas.append(past)

        for f in fechas:
            results = run_scraper_parallel(f.isoformat(), db)
            total_ganadas = 0
            for loteria in results.get("loterias", {}):
                res_list = db.query(Resultado).filter(
                    Resultado.loteria == loteria,
                    Resultado.fecha == results["fecha"],
                ).all()
                for r in res_list:
                    total_ganadas += procesar_apuestas_por_resultado(db, r)
            db.commit()
            db.add(Auditoria(
                usuario_id=None, accion="scheduler_scraper",
                descripcion=f"Auto {f}: {results.get('total', 0)} resultados, {total_ganadas} apuestas",
            ))
            db.commit()
    except Exception:
        db.rollback()
        db.add(Auditoria(
            usuario_id=None, accion="scheduler_scraper",
            descripcion=f"Error: {traceback.format_exc()[:500]}",
        ))
        db.commit()
    finally:
        db.close()


def job_reset_cupos():
    from app.database import SessionLocal
    from app.models import AcumuladoCupo

    db = SessionLocal()
    try:
        count = db.query(AcumuladoCupo).delete()
        db.commit()
        print(f"[cupos] {count} acumulados reseteados a las 00:00")
    except Exception:
        db.rollback()
        print(f"[cupos] Error reset: {traceback.format_exc()[:300]}")
    finally:
        db.close()


def start_scheduler():
    from app.database import SessionLocal
    from app.models import Config

    db = SessionLocal()
    try:
        cfg = db.query(Config).filter(Config.clave == "scheduler").first()
        data = json.loads(cfg.valor) if cfg else {}
        intervalo = int(data.get("intervalo_minutos", 60))
        habilitado = data.get("habilitado", True)
    except Exception:
        intervalo, habilitado = 60, True
    finally:
        db.close()

    if not habilitado:
        return

    scheduler.add_job(
        job_scraper,
        IntervalTrigger(minutes=intervalo),
        id="scraper_auto",
        replace_existing=True,
    )
    scheduler.add_job(
        job_reset_cupos,
        CronTrigger(hour=0, minute=0),
        id="reset_cupos_diario",
        replace_existing=True,
    )
    scheduler.start()
