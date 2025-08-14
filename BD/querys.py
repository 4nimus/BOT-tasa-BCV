
class QuerySQL:
    def __init__(self):
        pass
        
    def update_ma_monedas(self):
        return f"""
                    UPDATE [Prueba_CB].dbo.MA_MONEDAS
                    SET n_factor = :valor ,
                    c_observacio = :observacion ,
                    n_decimales = '4'
                    where c_codmoneda = :moneda
                """
    
    def insert_ma_historico_monedas(self):
        pass
        
    def insert_tr_pend_monedas(self):
        return f"""
                    INSERT INTO VAD10_admin.dbo.TR_PEND_MONEDAS
                        ([C_CODMONEDA]
                        ,[C_DESCRIPCION]
                        ,[N_FACTOR]
                        ,[B_PREFERENCIA]
                        ,[C_OBSERVACIO]
                        ,[B_ACTIVA]
                        ,[C_SIMBOLO]
                        ,[N_DECIMALES]
                        ,[TIPO_CAMBIO]
                        ,[bUsoEnPOS]
                        ,[CodigoISO]
                        ,[n_Porc_IGTF]
                        ,[c_Modalidad_IGTF])
                    select 
                        [C_CODMONEDA]
                        ,[C_DESCRIPCION]
                        ,[N_FACTOR]
                        ,[B_PREFERENCIA]
                        ,[C_OBSERVACIO]
                        ,[B_ACTIVA]
                        ,[C_SIMBOLO]
                        ,[N_DECIMALES]
                        --,[TIPO_CAMBIO]
                        ,[bUsoEnPOS]
                        ,[CodigoISO]
                        ,[n_Porc_IGTF]
                        ,[c_Modalidad_IGTF]
                    from VAD10_admin.dbo.MA_MONEDAS
                    """