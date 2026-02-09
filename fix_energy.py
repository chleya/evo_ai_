    # 设备能耗系数 (W)
    DEVICE_POWER = {
        'cuda': 10.0,  # GPU功耗
        'cpu': 5.0,    # CPU功耗
    }
    
    def __init__(self, device: str = 'cpu'):
        self.device = device