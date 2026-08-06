
from dask.distributed import Client, LocalCluster
from contextlib import contextmanager
import warnings

@contextmanager
def local_cluster(n_workers=16, threads_per_worker=1, memory_limit='20GB',
                  suppress_dask_warnings=False, use_dask_dashboard=True, dashboard_address=':7878'):

    if suppress_dask_warnings:
        warnings.filterwarnings(
            "ignore",
            message="Sending large graph of size.*",
            category=UserWarning,
            module="distributed.client"
        )

    if use_dask_dashboard:
        with LocalCluster(n_workers=n_workers, threads_per_worker=threads_per_worker,
                        memory_limit=memory_limit, dashboard_address=dashboard_address) as cluster:
            with Client(cluster) as client:
                print(f'LocalCluster started: {client.dashboard_link}')
                yield client
    else:
        yield None