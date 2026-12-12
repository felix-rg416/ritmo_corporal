# Mantiene conectado el Arduino sin importar en qué USB esté.
# Activar en este Execute DAT: Start y Device Change (NO Frame Start).


def onStart():
	op('script_puerto').module.buscar()
	return


def onDeviceChange():
	# Se enchufó o desenchufó algo: probar solo los puertos nuevos
	op('script_puerto').module.buscar(solo_nuevos=True)
	return
