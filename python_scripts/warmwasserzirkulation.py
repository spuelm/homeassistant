
import os
import datetime
import logging
#import python_scripts.myhelper



def zirculationController():

    global hass
    global data
    HASSKEY_LastMinOfDay = "zirk_temp_lastOnMinutesOfDay"
    HASSKEY_LastMax = "zirk_temp_lastMax"
    HASSKEY_LastTemp = "zirk_temp_lastTemp"
    TRIGGERTEMP = 70
    #txdt= python_scripts.myhelper.example()
    PUMPENLAUFZEIT = 5
    WARTEZEIT = 2
    logger = logging.getLogger()
 
    now = datetime.datetime.now()
    currentMinutesOfDay=now.hour*60 + now.minute
 
    hass_lastOnMinutesOfDay = int(hass.data.get(HASSKEY_LastMinOfDay,"0"))
    hass.data[HASSKEY_LastMinOfDay] = currentMinutesOfDay
    
    hass_LastMax = float(hass.data.get(HASSKEY_LastMax,"-5"))
    trigger_id=data["trigger_id"]
    isPumpRunning  = hass.states.get("switch.khz_sw_zirk").state=="on"
    prevTemp=1
    curTemp =2
    # wenn vom gerät getriggert dann die aktuellen werte holen
    if (trigger_id == "zirk_temp"):
        curTemp  = float(hass.states.get("sensor.khz_sw_zirk_temperatur").state)
        prevTemp = float(hass.data.get(HASSKEY_LastTemp,"0.1"))

        hass.data[HASSKEY_LastTemp] = curTemp

 
    logger.info("Triggered by "+trigger_id)
    # einige einfache Wächter
    if isPumpRunning:
        if (curTemp>hass_LastMax):
            hass_LastMax=curTemp
            hass.data[HASSKEY_LastMax]=hass_LastMax
        logger.info("Regel beendet da Pumpe bereits läuft.") 
        return
    if (curTemp>TRIGGERTEMP):
        logger.info("Regel beendet. Zieltemperatur "+str(TRIGGERTEMP)+"°C überschritten." ) 
        return
    if (currentMinutesOfDay<=WARTEZEIT+PUMPENLAUFZEIT+hass_lastOnMinutesOfDay):
        logger.info("Regel beendet. Noch in der Wartezeit." ) 
        return  
    if (currentMinutesOfDay<6*60+30 or currentMinutesOfDay>23*60+0):
        logger.info("Regel beendet. Vor 6:30 und nach 23:00 keine Zirkulation." ) 
        return
    if ( (hass_LastMax >0) and (hass_LastMax-curTemp<2)): #erst  2° unter maximum versuchen wir einen neustart
        logger.info("Regel beendet. Weniger als 2K unter MaxTemp. MAx="+ str(hass_LastMax)) 
        return
    curTempDelta=curTemp-prevTemp
    isTempAscending= (curTempDelta>0) #and (lastTempDelta>0) unpraktikabel
    if (curTemp<36.5):
        isTempAscending= (curTempDelta>0.5)
    logger.info("current="+str(curTemp)+" prev="+str(prevTemp)+" next trigger possible in "+ str(PUMPENLAUFZEIT+WARTEZEIT)+ 
            " curTempDelta="+ str(curTempDelta)+ " IsAscending="+str(isTempAscending) )
    if isTempAscending:
        # temperatur steigt merklich also scheint wasser zu laufen
        logger.info("pumpe an")
        hass.services.call("switch","turn_on",{"entity_id":"switch.khz_sw_zirk"})
        hass_LastMax=-5
        # Timer für OFF starten 
        def turn_off_pump():
            logger.info("Timer fired, Pumpe aus")
            hass.services.call("switch","turn_off",{"entity_id":"switch.khz_sw_zirk"})
        hass.helpers.event.async_call_later(PUMPENLAUFZEIT*60, lambda _: turn_off_pump())
    else:
        logger.info("Regel beendet. ZielNicht aufsteigend. " )
    # speichere die aktuellen werte für den nächsten durchlauf
    logger.info("Ende zirculationController")

zirculationController()

# f = os.open("/config/configs/fenster.xml", os.O_RDONLY)
# dta = os.read(f, 200000)
# myStr = dta.decode("UTF-8")
# logger.info(myStr)





'''

    // einige einfache Wächter
    logInfo("Zirkulation","triggered by "+triggeringItemName)

    if (KEHEI_ZIRK.state == ON){
        if (curTemp>lastMax){
              lastMax=curTemp
        }
        logInfo("Zirkulation","Regel beendet da Pumpe bereits läuft. Max=" + lastMax +"°") 
        return
    }
    if (curTemp>TRIGGERTEMP){
        logInfo("Zirkulation","Regel beendet. Zieltemperatur "+TRIGGERTEMP+"°C überschritten." ) 
        return
    }
    if (currentMinutesOfDay<=WARTEZEIT+PUMPENLAUFZEIT+lastOnMinutesOfDay){
        logInfo("Zirkulation","Regel beendet. Noch in der Wartezeit." ) 
        return
    }
    if (currentMinutesOfDay<6*60+30 || currentMinutesOfDay>23*60+0){
        logInfo("Zirkulation","Regel beendet. Vor 6:30 und nach 23:00 keine Zirkulation." ) 
        return
    }
    if ( (lastMax >0) &&(lastMax-curTemp<2)){ //erst  2° unter maximum versuchen wir einen neustart
        logInfo("Zirkulation","Regel beendet. Weniger als 2K unter MaxTemp. MAx="+ lastMax) 
        return
    }

    val curTempDelta=curTemp-prevTemp

    var isTempAscending= (curTempDelta>0) //&& (lastTempDelta>0) unpraktikabel
    if (curTemp<36.5){
         isTempAscending= (curTempDelta>0.5) 
    }
    logInfo("Zirkulation","current="+curTemp+" prev="+prevTemp+" next trigger possible in "+ (lastOnMinutesOfDay-currentMinutesOfDay+PUMPENLAUFZEIT+WARTEZEIT)+ 
            " curTempDelta="+ curTempDelta+ " IsAscending="+isTempAscending )

    lastTempDelta=curTempDelta

    if (isTempAscending ){
        // temperatur steigt merklich also scheint wasser zu laufen
        lastOnMinutesOfDay=currentMinutesOfDay
        logInfo("Zirkulation","pumpe an")
        KEHEI_ZIRK.sendCommand(ON)
        lastMax=-5
        // lauf tracken
        daycount = daycount+1
        weekcount = weekcount+1   
        monthcount = monthcount+1
        KEHEI_ZIRK_DAYCOUNT.postUpdate(daycount)
        KEHEI_ZIRK_WEEKCOUNT.postUpdate(weekcount)
        KEHEI_ZIRK_MONTHCOUNT.postUpdate(monthcount)
        // Timer für OFF starten 
        if (circTimer !== null) {
            logInfo("Zirkulation", "Timer rescheduled")
            circTimer.reschedule(now.plusMinutes(5))
        } else {
            circTimer = createTimer(now.plusMinutes(5), [ |
                circTimer=null
                logInfo("Zirkulation", "Timer fired, Pumpe aus")
                KEHEI_ZIRK.sendCommand(OFF)        
            ])
            logInfo("Zirkulation", "Timer created")
        }     
    } else {
      logInfo("Zirkulation","Regel beendet. ZielNicht aufsteigend. " ) 
    }

'''