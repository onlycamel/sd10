def __init__(self, page: ChromiumPage):
        self.page = page
        self.camera = Camera()
        self.ledger = None 
        self.scroller = ScrollEngine(page) # <--- NEW ENGINE