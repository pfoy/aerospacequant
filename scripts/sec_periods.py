"""Common filing context checks for the annual and quarterly SEC ledgers."""
from datetime import date

lhx='https://www.sec.gov/Archives/edgar/data/202058/000020205826000015/hrs-20260102.htm'
contract='RevenueFromContractWithCustomerExcludingAssessedTax'


def corrected_start(ticker,concept,item):
    if (ticker=='LHX' and concept==contract and item['accn']=='0000202058-26-000015'
            and item['form']=='10-K' and item['end']=='2026-01-02'
            and item.get('start')=='2025-10-04' and item['val']==21865000000):
        return '2025-01-04'
    return item.get('start')


def annual_filing(raw,ticker,cik):
    if int(raw['cik'])!=int(cik):
        raise ValueError('Issuer mismatch')
    tags={'revenue':['Revenues',contract,'RevenueFromContractWithCustomerIncludingAssessedTax','SalesRevenueNet'],
          'income':['NetIncomeLoss'],'cash':['NetCashProvidedByUsedInOperatingActivities'],
          'rd':['ResearchAndDevelopmentExpense','ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost']}
    filings={}
    for metric,concepts in tags.items():
        for concept in concepts:
            for item in raw['facts']['us-gaap'].get(concept,{}).get('units',{}).get('USD',[]):
                if item['form'] not in ('10-K','10-K/A') or item.get('fp')!='FY' or not item.get('fy'):
                    continue
                start=corrected_start(ticker,concept,item)
                end=item['end']
                if not start or not 350<=(date.fromisoformat(end)-date.fromisoformat(start)).days<=378:
                    continue
                if abs((date.fromisoformat(end)-date(item['fy'],12,31)).days)>110:
                    continue
                key=(end,item['filed'],item['accn'],start,item['fy'])
                filing=filings.setdefault(key,{})
                filing.setdefault(metric,{}).setdefault(concept,set()).add(item['val'])
    key=max(k for k,v in filings.items() if 'revenue' in v)
    end,filed,acc,start,fy=key
    fields=filings[key]
    result=dict(fiscalYear=fy,fiscalYearStart=start,fiscalYearEnd=end,accession=acc,filed=filed,
                filingUrl=f'https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace("-","")}/{acc}-index.htm',
                concepts={})
    for metric in tags:
        if metric=='rd' and metric not in fields:
            result[metric]=None
            continue
        concept,values=next(iter(fields[metric].items()))
        if len(values)!=1 or None in values:
            raise ValueError('Ambiguous annual fact')
        result[metric]=next(iter(values))
        result['concepts'][metric]=concept
    if ticker=='LHX' and acc=='0000202058-26-000015':
        result['filingUrl']=lhx
    return result
