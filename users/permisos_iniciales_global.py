import logging

from django.contrib.auth.models import Group, Permission
from django.core.exceptions import ObjectDoesNotExist
from django.db.models.signals import post_migrate
from django.dispatch import receiver

logger = logging.getLogger(__name__)


def get_permisos_por_codename(codename: str) -> list[str]:
    return list(
        Permission.objects.filter(codename__startswith=codename).values_list("codename", flat=True)
    )


@receiver(post_migrate)
def crear_o_actualizar_grupos(sender, **kwargs) -> None:
    """Crea los cuatro grupos y les asigna permisos por prefijo de codename.

    permissions.set() reemplaza la lista. Un cambio manual en estos grupos
    se pierde en el próximo migrate.
    """
    try:
        permisos_add = get_permisos_por_codename("add_")
        permisos_change = get_permisos_por_codename("change_")
        permisos_delete = get_permisos_por_codename("delete_")
        permisos_view = get_permisos_por_codename("view_")
        permisos_download = get_permisos_por_codename("download_")
        permisos_import = get_permisos_por_codename("import_")
        permisos_validate = get_permisos_por_codename("validate_")

        grupos_permisos = {
            "Administrador General": list(
                set(
                    permisos_add
                    + permisos_change
                    + permisos_delete
                    + permisos_view
                    + permisos_download
                    + permisos_import
                    + permisos_validate
                )
            ),
            "Operador": list(
                set(
                    permisos_add
                    + permisos_change
                    + permisos_view
                    + permisos_download
                    + permisos_import
                )
            ),
            "Auditor": permisos_view,
            "cliente": permisos_view + permisos_download,
        }

        for nombre_grupo, codenames in grupos_permisos.items():
            grupo, _ = Group.objects.get_or_create(name=nombre_grupo)
            permisos = Permission.objects.filter(codename__in=codenames)
            grupo.permissions.set(permisos)
    except ObjectDoesNotExist as exc:
        logger.warning("[GRUPOS] Permisos aún no disponibles: %s", exc)
    except Exception as exc:
        logger.error("[GRUPOS] Error inesperado: %s", exc)
