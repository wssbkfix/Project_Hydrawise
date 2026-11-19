import openpyxl as opxl
from datetime import datetime
import hydraUtilities as utl 
import os 
import sys 
## open first sheet in workkbook

def readExcelWorkbook(HydraDict, inputSheet):

    path = HydraDict['Path'][1] + inputSheet

    try:
        wb = opxl.load_workbook(filename=path ) 
    except FileNotFoundError  as e: 
        print(f"file not found : {e} ")
        print("Please ensure the file is in the .xlsx format.")
        return
    except opxl as e:
        print("OPENPYXL error :  {e}")
    
       
    wsList = wb.sheetnames
   
    openSheet = wb.active 
    
    roseSheet =[]
    shrubsheet = []
    treeSheet = []

    ##dateArr = utl.getDateParms(HydraDict)
    month  = (HydraDict["YearMonth"][1])[5:7]
    ##month = yearMonth[5:7]
    startDay = HydraDict["StartDay"][1]
    endDay   =  HydraDict["EndDay"][1]
    
    for wssheet in wsList:
        openSheet = wb[wssheet]
        wb.iso_dates = True
        for row in openSheet.iter_rows(values_only=True, min_row=1,min_col=1, max_col=4):
            i=0
            rowLine = []
            rowLine.append(wssheet)
            for cell in row:
                result = isinstance(cell,datetime)
                if isinstance(cell,datetime):
                    if i == 0:
                        rowLine.append(cell.strftime('%Y-%m-%d'))
                        i += 1
                    else: 
                        rowLine.append(cell.strftime('%H:%M:%S'))
                else:
                    rowLine.append(cell)

            if (rowLine[1] != 'Date' and
                rowLine[1] is not None):   ## header 
                lineMonth = rowLine[1][5:7]
                lineDay =   rowLine[1][8:10]
            else:
                lineMonth = '99'
                lineDay = '99' 

            if lineMonth == month:
                if lineDay >= startDay and lineDay <= endDay:
                    if wssheet == 'Roses':
                        roseSheet.append(rowLine)
                    elif wssheet == 'Shrubs':
                        shrubsheet.append(rowLine)
                    elif wssheet == 'Trees':
                        treeSheet.append(rowLine)
            
    wb.close()  
    return [roseSheet, shrubsheet, treeSheet]


def getSheetType(sheetPath):
    fileName = os.path.basename(sheetPath)
    group = "_Sch"
    if group in fileName:
        return "SCH" 
    group = "SCH"
    if group in fileName:
        return "SCH" 
    group = 'Usg'
    if group in fileName:
        return "USG"
    group = 'USG'
    if group in fileName:
        return 'USG'

    return 'None'

def readOnlyDateCol(HydraDict,Type,colIdx):
    ## 1 - read config report 
    Path = HydraDict['Path'][1]
    if Type == 'SCH':
        workBook = Path + HydraDict['InputSchedule'][1]
    else: 
        workBook = Path + HydraDict['InputUsage'][1]

    ## 2 - read Excel input file 
    wb = opxl.load_workbook(workBook)  ## assume shrubs represents all 3 sheets 
    ws = wb['Shrubs'] 

    # Assume dates are in column A, starting from row 2 (skipping header at row 1)
    min_row = 2
    max_row = ws.max_row

    # Extract cell values, filtering out None or non-date entries if needed
    date_values = [
        ws.cell(row=row, column=colIdx).value
        for row in range(min_row, max_row + 1)
        if ws.cell(row=row, column=colIdx).value is not None
    ]

    if date_values:
        min_date = min(date_values)
        max_date = max(date_values)
    else:
        min_date = datetime.date.min 
        max_date = datetime.date.min 

    return min_date.strftime('%Y-%m-%d'), max_date.strftime('%Y-%m-%d')
