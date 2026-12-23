def reduction_percent(initial_mw, final_mw):
    if initial_mw <= 0 or final_mw < 0:
        raise ValueError("Invalid molecular weight")
    return 100*(initial_mw-final_mw)/initial_mw
