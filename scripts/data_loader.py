import kagglehub

def get_dataset_path():
    path = kagglehub.dataset_download("olistbr/brazilian-ecommerce")
    return path
