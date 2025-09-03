CREATE KEYSPACE IF NOT EXISTS crypto WITH REPLICATION={
    'class':'SimpleStrategy',
    'replication_factor':1
};

USE crypto;

 CREATE TABLE crypto.staging(
    symbol TEXT,
    mins INT,
    price DOUBLE,
    closetime TIMESTAMP, 
    PRIMARY KEY (symbol, closetime)
);