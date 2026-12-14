#!/usr/bin/python
# -*- coding: utf-8 -*-
import sqlite3
import parameters as gl
from stdio import delete_all_files, dir_ok


def init_database():
    """ define o caminho da db"""
    gl.DATABASE = gl.ROOT_PATH + '/db/' + 'saft.sqlite3'
    dir_ok(gl.ROOT_PATH + '/db/')
    delete_all_files(gl.ROOT_PATH + '/db/')
    try:
        conn = sqlite3.connect(gl.DATABASE)
    except Exception as e:
        # print(e)
        # print(gl.DATABASE)
        print('exit')
        exit(99)
    cursor = conn.cursor()

    cursor.execute('''DROP TABLE IF EXISTS header''')
    cursor.execute('''DROP TABLE IF EXISTS customers''')
    cursor.execute('''DROP TABLE IF EXISTS products''')
    cursor.execute('''DROP TABLE IF EXISTS sales_header''')
    cursor.execute('''DROP TABLE IF EXISTS sales_lines''')
    cursor.execute('''DROP TABLE IF EXISTS sales_footer''')
    cursor.execute('''DROP TABLE IF EXISTS payment_header''')
    cursor.execute('''DROP TABLE IF EXISTS payment_lines''')
    cursor.execute('''DROP TABLE IF EXISTS payment_footer''')
    cursor.execute('''DROP TABLE IF EXISTS movement_header''')
    cursor.execute('''DROP TABLE IF EXISTS movement_lines''')
    cursor.execute('''DROP TABLE IF EXISTS movement_footer''')
    cursor.execute('''DROP TABLE IF EXISTS working_header''')
    cursor.execute('''DROP TABLE IF EXISTS working_lines''')
    cursor.execute('''DROP TABLE IF EXISTS working_footer''')
    cursor.execute('''DROP TABLE IF EXISTS tax_table''')
    cursor.execute('''DROP TABLE IF EXISTS tax_type''')
    cursor.execute('''DROP TABLE IF EXISTS payments_mt''')
    cursor.execute('''DROP TABLE IF EXISTS movement_type''')
    cursor.execute('''DROP TABLE IF EXISTS suppliers''')
    cursor.execute('''DROP TABLE IF EXISTS e_factura''')
    cursor.execute('''DROP TABLE IF EXISTS master''')
    cursor.execute('''DROP TABLE IF EXISTS transactions''')
    cursor.execute('''DROP TABLE IF EXISTS journals''')
    cursor.execute('''DROP TABLE IF EXISTS countrys''')
    cursor.execute('''DROP TABLE IF EXISTS accounts''')
    cursor.execute('''DROP TABLE IF EXISTS journals''')
    cursor.execute('''DROP TABLE IF EXISTS jornal_transactions''')
    cursor.execute('''DROP TABLE IF EXISTS transaction_lines''')
    cursor.execute('''DROP TABLE IF EXISTS product_types''')
    cursor.execute('''DROP TABLE IF EXISTS transaction_types''')
    cursor.execute('''DROP TABLE IF EXISTS grouping_category''')
    cursor.execute('''DROP TABLE IF EXISTS invoice_status''')
    cursor.execute('''DROP TABLE IF EXISTS source_billing''')
    cursor.execute('''DROP TABLE IF EXISTS invoice_type''')
    cursor.execute('''DROP TABLE IF EXISTS stock_lines''')
    cursor.execute('''DROP TABLE IF EXISTS tax_accounting_basis''')
    conn.commit()
    conn.close()
    # cria as tabelas  indexes de dados
    create_tables()
    create_indexes()
    insert_data()

def create_tables():
    conn = sqlite3.connect(gl.DATABASE)
    cursor = conn.cursor()

    cursor.execute('''DROP TABLE IF EXISTS header''')
    cursor.execute('''DROP TABLE IF EXISTS customers''')
    cursor.execute('''DROP TABLE IF EXISTS products''')
    cursor.execute('''DROP TABLE IF EXISTS sales_header''')
    cursor.execute('''DROP TABLE IF EXISTS sales_lines''')
    cursor.execute('''DROP TABLE IF EXISTS sales_footer''')
    cursor.execute('''DROP TABLE IF EXISTS payment_header''')
    cursor.execute('''DROP TABLE IF EXISTS payment_lines''')
    cursor.execute('''DROP TABLE IF EXISTS payment_footer''')
    cursor.execute('''DROP TABLE IF EXISTS movement_header''')
    cursor.execute('''DROP TABLE IF EXISTS movement_lines''')
    cursor.execute('''DROP TABLE IF EXISTS movement_footer''')
    cursor.execute('''DROP TABLE IF EXISTS working_header''')
    cursor.execute('''DROP TABLE IF EXISTS working_lines''')
    cursor.execute('''DROP TABLE IF EXISTS working_footer''')
    cursor.execute('''DROP TABLE IF EXISTS tax_table''')
    cursor.execute('''DROP TABLE IF EXISTS tax_type''')
    cursor.execute('''DROP TABLE IF EXISTS payments_mt''')
    cursor.execute('''DROP TABLE IF EXISTS movement_type''')
    cursor.execute('''DROP TABLE IF EXISTS suppliers''')
    cursor.execute('''DROP TABLE IF EXISTS e_factura''')
    # cursor.execute('''DROP TABLE IF EXISTS master''')
    cursor.execute('''DROP TABLE IF EXISTS transactions''')
    cursor.execute('''DROP TABLE IF EXISTS journals''')
    cursor.execute('''DROP TABLE IF EXISTS countrys''')

    conn.commit()

    #  tabelas do e-factura
    cursor.execute('''create table e_factura(
        sector  varchar(40),
        tax_number varchar(12),
        company varchar (255),
        invoice_no varchar(30),
        atcud varchar(50),
        type varchar(30),
        system_date date,
        total numeric(10,2),
        vat   numeric(10,2),
        gross  numeric(10,2),
        status varchar(20),
        sendby_company integer,
        sendby_me     integer);
        ''')


    conn.commit()

    # Create a table
    cursor.execute('''create table header
    (
        header_id                   INTEGER PRIMARY KEY AUTOINCREMENT,
        audit_file_version          varchar(8)    ,
        company_id                  varchar(50)   ,
        tax_registration_number     integer       ,
        tax_accounting_basis        varchar(60)          ,
        company_name                varchar(100)  ,
        address_detail              varchar(210)  ,
        city                        varchar(50)   ,
        postal_code                 varchar(20)   ,
        country                     char(2)       ,
        company_address             varchar(255)  ,
        fiscal_year                 integer       ,
        start_date                  date          ,
        end_date                    date          ,
        currency_code               char(3)       ,
        date_created                date          ,
        tax_entity                  varchar(20)   ,
        product_company_tax_id      varchar(30)   ,
        software_certificate_number smallint      ,
        product_id                  varchar(255)  ,
        product_version             varchar(30)   ,
        telephone                   varchar(20)   ,
        email                       varchar(25)   ,
        website                     varchar(60),
        file_hash                   varchar (255),
        file_name                   varchar(255)
           
    )''')

    cursor.execute('''create table customers
    (   customer_id            varchar(30)  ,
        account_id             varchar(30)  ,
        customer_tax_id        varchar(30)  ,
        company_name           varchar(100) ,
        address_detail         varchar(210) ,
        city                   varchar(50)  ,
        postal_code            varchar(20)  ,
        country                char(2)      ,
        self_billing_indicator integer      ,
        customer               varchar(30)  ,
        invoices               integer     default 0,
        credit_notes           integer     default 0,
        reciptes               integer     default 0,
        stock_doc              integer     default 0,
        working_doc            integer     default 0,
        invoice_pay            integer     default 0,
        payments               numeric (10,4) default 0.0,
        credit                 numeric (10,4)    default 0.0,
        credit_t               numeric (10,4)    default 0.0,
        debit                  numeric (10,4)    default 0.0,
        debit_t                numeric (10,4)    default 0.0,
        balance                numeric (10,4)    default 0.0
    );''')

    cursor.execute('''create table suppliers(
        supplier_id            varchar(30)  ,
        account_id             varchar(30)  ,
        supplier_tax_id        varchar(30)  ,
        company_name           varchar(100) ,
        contact                varchar(50) ,
        building_number        varchar(10) ,
        address_detail         varchar(210) ,
        city                   varchar(50)  ,
        postal_code            varchar(20)  ,
        country                char(2)      ,
        self_billing_indicator integer      ,
        customer               varchar(30)  ,
        invoices               integer     default 0,
        credit_notes           integer     default 0,
        reciptes               integer     default 0,
        stock_doc              integer     default 0,
        working_doc            integer  default 0,
        invoice_pay            integer     default 0,
        payments               numeric (10,4) default 0,
        credit                 numeric (10,4)    default 0,
        credit_t               numeric (10,4)    default 0,
        debit                  numeric (10,4)    default 0,
        debit_t                numeric (10,4)    default 0,
        balance                numeric (10,4)    default 0
    );''')

    cursor.execute('''create table products
    (
        product_type           char         not null,
        product_code           varchar(60)  not null,
        product_company_tax_id varchar(30),
        product_description    varchar(200) not null,
        product_group          varchar(50)  not null,
        product_id             varchar(255),
        product_number_code    varchar(60)  not null,
        product_version        varchar(30),
        price_min              numeric(10,2) default 0.0,
        price_min_inc            numeric(10,2) default 0.0,
        price_max              numeric(10,2) default 0.0,
        price_max_inc            numeric(10,2) default 0.0,
        price_first            numeric(10,2) default 0.0,
        price_first_inc          numeric(10,2) default 0.0,
        price_last             numeric(10,2) default 0.0,
        price_last_inc           numeric(10,2) default 0.0,
        sale_first             date,
        sale_last              date,
        price_first_vat        varchar(5),
        price_last_vat         varchar(5),
        stock_sale             numeric(10,3) default 0.0,
        stock_return           numeric(10,3) default 0.0,
        stock_real             numeric(10,3) default 0.0,
        stock_doc              numeric(10,3) default 0.0,
        credit                 numeric(10,5) default 0.0,
        credit_inc               numeric(10,2) default 0.0,
        debit                  numeric(10,2) default 0.0,
        debit_inc                numeric(10,2) default 0.0,
        balance                numeric(10,2) default 0.0, 
        balance_inc              numeric(10,2) default 0.0,
        tax_entity             varchar(255) 
        );''')

    cursor.execute('''create table sales_header
    (
        invoice_no                      varchar(60)  not null,
        atcud                           varchar(100) not null,
        invoice_status                  char         not null default 'F',
        invoice_status_date             timestamp    not null,
        doc_status_source_id            varchar(30)  not null,
        source_billing                  char(1)         not null default 'P',
        period                          integer      not null,
        invoice_date                    timestamp    not null,
        invoice_type                    char(2)      not null,
        self_billing_indicator          char(2)      not null,
        -- cash_vat_scheme_indicator       char         not null,
        -- third_parties_billing_indicator char         not null,
        source_id                       varchar(30)  not null,
        -- eac_code                        varchar(5)   not null,
        system_entry_date               timestamp    not null,
        customer_id                     varchar(30)  not null,
        payments                        text,
        serie                           varchar(30),
        number                          varchar(12),
        -- sht_delivery_id                 varchar(70),
        -- sht_delivery_date               data,
        -- sht_warehouse_id                varchar(50),
        -- sht_address_detail              varchar(200),
        -- sht_city                        varchar(50),
        -- sht_postal_code                 varchar(20),
        -- sht_region                      varchar(50),
        -- sht_country                     varchar(2),
        -- shf_delivery_date               data,
        -- shf_address_detail              varchar(200),
        -- shf_city                        varchar(50),
        -- shf_postal_code                 varchar(20),
        -- shf_region                      varchar(50),
        -- shf_country                     varchar(2),
        invoice_hash                    uuid  not null
    );''')

    cursor.execute('''create table sales_lines
    (
        line_number         integer        ,
        originating_on      varchar (60),
        order_date          date, 
        product_code        varchar(60)  ,
        product_description varchar(200)   ,
        quantity            numeric(10, 4) ,
        unit_of_measure     varchar(20)    ,
        unit_price          numeric(10, 4) ,
        tax_base            numeric(10,5) default 0.0,
        tax_point_date      date,
        reference           varchar (60),
        reason              varchar (50),
        description         varchar(255)   ,
        serial_number       varchar(100)   ,
        amount              numeric(10,2),
        debit_amount        numeric(10, 5) ,
        credit_amount       numeric(10, 5) ,
        tax_type            varchar(3)        ,
        tax_country_region  varchar(2)        ,
        tax_code            varchar(10)    ,
        tax_percentage      numeric(10, 5) ,
        tax_amount          numeric(10, 2) ,
        tax_exemption_code  varchar(3),
        tax_exemption_reason varchar(60),
        arc_no               varchar(21),
        iec_amount_no        numeric (10,5) default 0.0,
        invoice_date        date,
        settlement_amount   numeric(10, 4) ,
        iec_amount          numeric(10,2) default 0.0,
        customer_id         varchar(30),
        invoice_hash        uuid           not null,
        tax_entity             varchar(255),
        tax_registration_number varchar(30)
    );''')

    cursor.execute('''create table sales_footer(
--        sales_footer_id   INTEGER PRIMARY KEY AUTOINCREMENT,
        tax_payable       numeric(10, 2) not null,
        net_total         numeric(10, 2) not null,
        gross_total       numeric(10, 2) not null,
        settlement_date   date           not null,
        payment_mechanism char(2)        not null,
        payment_amount    numeric(10, 2),
        payment_date      date           not null,
        WithholdingTaxType char(3),
        WithholdingTaxDescription varchar(60),
        WithholdingTaxAmount numeric(10,2) default 0.0,
        invoice_hash      uuid
    );''')

    cursor.execute('''create table payment_header
    (payment_header_id INTEGER
        primary key autoincrement,
    payment_ref_no      varchar(60)  not null,
    atcud               varchar(100) ,
    period              INTEGER      not null,
    transaction_id      varchar(70)  ,
    transaction_date    timestamp    ,
    payment_type        varchar(2)   ,
    description         varchar(200) ,
    system_id           varchar(30)  ,
    payment_status      char         ,
    payment_status_date timestamp    ,
    source_id           varchar(30)  ,
    source_payment      varchar(2)   ,
    system_entry_date   timestamp    ,
    customer_id         varchar(30)  not null,
    reason              varchar(50),
    payment_mechanism   varchar(2) default 'NU',
    payment_amount      numeric(10, 4),
    payment_date        date,
    serie               varchar(30),
    number              varchar(12),
    payment_hash        uuid    not null
    );''')

    cursor.execute('''create table payment_lines
    (     line_number                 INTEGER,
    payment_ref_no              varchar(60),
    originating_on              varchar(60) not null,
    invoice_date                timestamp,
    description                 TEXT,
    settlement_amount           numeric(10, 4),
    debit_amount                numeric(10, 4),
    credit_amount               numeric(10, 4),
    -- tax_type                    varchar(3)     default 'IVA',
    -- tax_country_region          varchar(5)     default 'PT',
    tax_code                    varchar(10),
    tax_percentage              numeric(10, 4),
    tax_amount                  numeric(10, 4),
    tax_exemption_reason        varchar(60),
    tax_exemption_code          varchar(3),
    tax_payable                 numeric(10, 4),
    currency_code               varchar(3)     default 'EUR',
    -- exchange_rate               numeric(10, 4) default 'EUR',
    withholding_tax_type        varchar(3)     default 'IRS',
    withholding_tax_description varchar(60),
    withholding_tax_amount      numeric(10, 4),
    customer_id         varchar(30),
    payment_hash                uuid  not null,
    tax_entity                  varchar(255),
    tax_registration_number     varchar(30)
    );''')

    cursor.execute('''create table payment_footer
    (
    tax_payable numeric(10,4) not null,
    net_total   numeric(10,4) not null,
    gross_total numeric(10,4) not null,
    customer_id varchar(30)  not null, 
    payment_hash     uuid         not null
    );''')

    cursor.execute(''' create table movement_header
    (
    document_number         varchar(60)  not null,
    ATCUD                   varchar(100) ,
    movement_status         varchar(1),
    movement_status_date    timestamp,
    source_billing          varchar(1),
    period                  integer  ,
    movement_date           timestamp ,
    movement_type           varchar(2),
    system_entry_date       timestamp ,
    transaction_id          varchar(70) ,
    customer_id             varchar(30) ,
--    company_name            varchar(100),
--    customer_tax_id         varchar(30),
--    address_detail          varchar(210),
--    city                    varchar(50),
--    postal_code             varchar(20),
--    country                 varchar(2),
    supplier_id             varchar(30)  ,
    source_id               varchar(30) ,
    eac_code                varchar(5) ,
    movement_comments       varchar(60),
    sht_delivery_id         varchar(255),
    sht_delivery_date       timestamp,
    warehouse_id            varchar(50),
    location_id             varchar(30),
    sht_building_number     varchar(10),
    sht_street_name         varchar(200) ,
    sht_address_detail      varchar(200) ,
    sht_city                varchar(50)  ,
    sht_postal_code         varchar(20) ,
    sht_region              varchar(50) ,
    sht_country             varchar(2) ,
    shf_building_number     varchar(10),
    shf_street_name         varchar(200) ,
    shf_address_detail      varchar(200) ,
    shf_city                varchar(50)  ,
    shf_postal_code         varchar(20) ,
    shf_region              varchar(50) ,
    shf_country             varchar(2) ,
    movement_end__time      timestamp,    
    movement_start_time      timestamp,
    at_doc_code_id           varchar(200),    
    serie               varchar(30),
    number              varchar(12),
    document_hash uuid  not null );''')

    cursor.execute('''create table movement_lines
    (
        line_number         integer,
        origination_on      varchar (60),
        order_date timestamp ,
        product_code        varchar(60)  ,
        product_description varchar(200) ,
        quantity           numeric(10, 4),
        unit_of_measure      varchar(20) ,
        unit_price          numeric(10, 4),
        description        varchar(255) ,
        serial_number      varchar(100),
        debit_amount        numeric(10, 4),
        credit_amount        numeric(10, 4),
        tax_type            char(3) ,
        tax_country_region   char(3)       ,
        tax_code            varchar(10)    ,
        tax_percentage      numeric(10, 2) ,
        tax_exemption_reason varchar(60) ,
        tax_exemption_code varchar(3) ,
        settlement_amount   numeric(10, 4),
        arc_no               varchar (21),
        iec_amount           numeric (10,4) default 0.0,      
        document_hash      uuid           not null,
        tax_entity             varchar(255),
        tax_registration_number varchar(30)
    );''')

    cursor.execute('''create table movement_footer
    (
    tax_payable numeric(10,2) not null,
    net_total numeric(10,2)  not null,
    gross_total numeric(10,2) not null,
    document_hash   uuid not null
        );''')

    cursor.execute('''create table working_header(
    document_number    varchar(60) ,
    atcud              varchar(100),
    work_status        varchar(1),
    work_status_date   timestamp,
    reason             varchar(50) ,
    source_id          varchar(30),
    source_billing     varchar(1),
    period             integer default 0,
    work_date          timestamp ,
    work_type          varchar(2),
    creator_source_id  varchar(30) ,
    eacc_code          varchar(5) ,
    customer_id        varchar(30) ,
--     company_name            varchar(100),
--     customer_tax_id         varchar(30),
--     address_detail          varchar(210),
--     city                    varchar(50),
--     postal_code             varchar(20),
--     country                 varchar(2),
    system_entry_date  timestamp,
    serie               varchar(30),   
    number              varchar(12),   
    working_doc uuid not null);''')

    cursor.execute('''create table working_lines(
    line_number         integer ,
    originating_on      varchar(60),
    order_date          date,
    product_code        varchar(60) ,
    product_description varchar(200) ,
    quantity            number(10,5) default 0.0,
    unit_of_measure     varchar(20) ,
    unit_price          number(10,5) ,
    tax_base            number(10,5) default 0.0,
    tax_point_date      timestamp ,
    reference           varchar(60) ,
    reason              varchar(50),
    description         varchar (200),
    serial_number       varchar(100),
    amount              numeric(10,2),
    credit_amount       number(10,5) default 0.0 ,
    debit_amount        number(10,5) default 0.0,
    tax_type            varchar(3) ,
    tax_country_region  varchar(5) ,
    tax_code            varchar(10) ,
    tax_percentage      number(10,2) default 0.0,
    tax_amount          number(10,2) default 0.0,
    tax_exemption_reason varchar(60) ,
    tax_exemption_code  varchar(3) ,
    settlement_amount   number(10,5)  default 0.0,
    arc_no              varchar(21),
    iec_amount          number (10,5) default 0.0,
    working_doc         uuid not null,
    tax_entity             varchar(255),
    tax_registration_number varchar(30)
    );''')

    cursor.execute('''create table working_footer(
        tax_payable        number(10,2) default 0.0,
        net_total          number(10,2) default 0.0,
        gross_total        number(10,2) default 0.0,
        currency_code      varchar(3) default 'EUR',
        currency_amount    number(10,2) default 0.0 ,
        exchange_rate      number(10,2) default 0.0,
         working_hash      uuid         not null);
        ''')

    cursor.execute('''create table tax_table(
        tax_type        varchar(3) default 'IVA' ,
        tax_country_region  varchar(5) ,
        tax_code varchar(10) ,
        description varchar(255) ,
        tax_expiration_date datetime ,
        tax_percentage numeric(10,2) default 0.0,
        tax_amount nuemric(10,2) default 0.0);
    ''')

    cursor.execute('''create table tax_type(
             tax_name  varchar(3) not null constraint tax_type_pk  primary key,
             tax_type_description varchar(60));''')



    cursor.execute('''create table payments_mt(
            payment_name        varchar(2) constraint payment_name_pk primary key,
            payment_description varchar(60) );''')

    cursor.execute(''' create table countrys(
        name text,
        alpha_2 varchar(2),
        alpha_3 varchar(3),
        country_code text,
        iso_3166_2 text,
        region text,
        sub_region text,
        intermediate_region text,
        region_code text,
        sub_region_code text,
        intermediate_region_code text);
         ''')
    cursor.execute('''create table accounts (
    account_id varchar(30),
    account_description varchar(30),
    opening_debit_balance  numeric(10,2),
    opening_credit_balance numeric(10,2),
    closing_debit_balance numeric(10,2),
    closing_credit_balance numeric(10,2),
    grouping_category varchar(2),
    grouping_code varchar(30),
    taxonomy_code integer);
        ''')

    cursor.execute('''create table journals(
        journal_id  varchar(30),
        description varchar(60) );                
        ''')

    cursor.execute('''create table transactions(
        transaction_id varchar(70),
        period integer, 
        transaction_date date,
        source_id varchar(30),
        description varchar(200),
        doc_archival_number varchar(20),
        transaction_type varchar(1),
        gl_posting_date date,
        customer_id varchar(30),
        supplier_id varchar(30),
        journal_id varchar (30)  not null );                
        ''')

    cursor.execute('''create table transaction_lines(
        record_id varchar(30), 
        account_id varchar(30),
        source_document_id varchar(60),
        system_entry_date  timestamp, 
        description varchar(200),
        credit_amount number(10,2),        
        debit_amount  number(10,2),
        transaction_id varchar(70) not null
        );                
        ''')
    cursor.execute('''create table product_types
        (ptype_id varchar(1) not null,
        ptype_name varchar(100)
        );''')

    cursor.execute('''create table transaction_types
        (tr_type_id varchar(1) not null,
        tr_type_name varchar(50)
        );''')

    cursor.execute('''create table grouping_category
        (gr_cat_id varchar(2) not null,
        gr_cat_name varchar(50)
        );''')
    cursor.execute('''create table invoice_status
        (in_stat_id varchar(2) not null,
         in_stat_name varchar(50)
        );''')
    cursor.execute('''create table source_billing
        (billing_id varchar(2) not null,
        billing_name varchar(50)
        );''')
    cursor.execute('''create table invoice_type
        (in_type_id varchar(2) not null,
         in_type_name varchar(50)
        );''')
    cursor.execute('''create table tax_accounting_basis
       (tax_basis_id varchar(2) not null,
        tax_basis_name varchar(50)
       );''')
    conn.commit()
    conn.close()

def create_indexes():
    conn = sqlite3.connect(gl.DATABASE)
    cursor = conn.cursor()
    cursor.execute('''create index grouping_category_gr_cat_id_index on grouping_category (gr_cat_id); ''')
    cursor.execute('''create unique index payments_mechanism_payment_name_uindex  on payments_mt (payment_name);''')
    cursor.execute('''create unique index customers_customer_id_uindex on customers (customer_id);''')
    cursor.execute('''create unique index products_product_code_uindex on products (product_code);''')
    cursor.execute('''CREATE INDEX sales_header_invoice_no_idx on sales_header(invoice_no);''')
    cursor.execute('''CREATE INDEX sales_header_invoice_hash_idx on sales_header(invoice_hash);''')
    cursor.execute('''CREATE INDEX sales_lines_invoice_hash_idx on sales_lines(invoice_hash);''')
    cursor.execute('''CREATE INDEX sales_footer_invoice_hash_idx on sales_footer(invoice_hash);''')
    cursor.execute('''create unique index customers_customer_id_customer_tax_id_uindex on customers (customer_id, customer_tax_id);''')
    cursor.execute('''create unique index products__index_code on products (product_code, product_id);''')
    cursor.execute('''create index sales_lines_index_invoice_hash on sales_lines (invoice_hash);''')
    cursor.execute('''create index sales_lines_index_product_code on sales_lines (product_code);''')
    cursor.execute('''create index payment_lines__index_hash on payment_lines (payment_hash);''')
    cursor.execute('''create index payment_footer__index_hash on payment_footer (payment_hash); ''')

    cursor.execute('''create table movement_type( mov_name  varchar(2) not null constraint mov_type_pk  primary key, mov_type_description varchar(60));''')
    cursor.execute('''create index sales_lines__index_tax_point_date on sales_lines (tax_point_date);''')
    cursor.execute('''create index products_product_code_product_id_index on products (product_code, product_id);''')
    cursor.execute('''create index customers_customer_id_customer_tax_id_index on customers (customer_id, customer_tax_id);''')
    cursor.execute('''create unique index countrys_alpha_2_uindex on countrys (alpha_2);''')
    cursor.execute('''create unique index tax_type_tax_name_uindex on tax_type (tax_name);''')
    cursor.execute('''create unique index product_types_ptype_id_uindex on product_types (ptype_id);''')
    conn.commit()
    conn.close()

def insert_data():
    conn = sqlite3.connect(gl.DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        '''insert INTO tax_type (tax_name, tax_type_description) VALUES ('IVA', 'Imposto sobre o valor acrescentado, para o regime de IVA de Caixa');''')
    cursor.execute('''INSERT INTO tax_type (tax_name, tax_type_description) VALUES ('IS', 'Imposto de Selo');''')
    cursor.execute(
        '''INSERT INTO tax_type (tax_name, tax_type_description) VALUES ('NS', 'Não sujeito a IVA ou IS');''')
    # ver pag. 105 da portaria
    cursor.execute('''INSERT INTO tax_accounting_basis (tax_basis_id, tax_basis_name) VALUES ('C', 'Contabilidade');''')
    cursor.execute('''INSERT INTO tax_accounting_basis (tax_basis_id, tax_basis_name) VALUES ('F', 'Faturação');''')
    cursor.execute('''INSERT INTO tax_accounting_basis (tax_basis_id, tax_basis_name) VALUES ('E', 'Faturação emitida por terceiros');''')
    cursor.execute('''INSERT INTO tax_accounting_basis (tax_basis_id, tax_basis_name) VALUES ('I', 'Contabilidade integrada com a Faturação');''')
    cursor.execute('''INSERT INTO tax_accounting_basis (tax_basis_id, tax_basis_name) VALUES ('P', 'Faturação Parcial');''')
    cursor.execute('''INSERT INTO tax_accounting_basis (tax_basis_id, tax_basis_name) VALUES ('R', 'Recibos');''')
    cursor.execute('''INSERT INTO tax_accounting_basis (tax_basis_id, tax_basis_name) VALUES ('S', 'Autofaturação');''')
    cursor.execute('''INSERT INTO tax_accounting_basis (tax_basis_id, tax_basis_name) VALUES ('T', 'Documentos de Transporte');''')
    cursor.execute('''INSERT INTO tax_accounting_basis (tax_basis_id, tax_basis_name) VALUES ('A', 'Angola');''')
    
    

    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Afeganistão', 'AF', 'AFG', '004', 'ISO 3166-2:AF', 'Ásia', 'Sul da Ásia', '', '142', '034', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Albânia', 'AL', 'ALB', '008', 'ISO 3166-2:AL', 'Europa', 'Sul da Europa', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Argélia', 'DZ', 'DZA', '012', 'ISO 3166-2:DZ', 'África', 'Norte da África', '', '002', '015', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Andorra', 'AD', 'E', '020', 'ISO 3166-2:AD', 'Europa', 'Sul da Europa', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Angola', 'AO', 'AGO', '024', 'ISO 3166-2:AO', 'África', 'África Subsariana', 'África Média', '002', '202', '017');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Antígua e Barbuda', 'AG', 'ATG', '028', 'ISO 3166-2:AG', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Argentina', 'AR', 'ARG', '032', 'ISO 3166-2:AR', 'Américas', 'América Latina e Caribe', 'América do Sul', '019', '419', '005');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Armênia', 'AM', 'ARM', '051', 'ISO 3166-2:AM', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Austrália', 'AU', 'AUS', '036', 'ISO 3166-2:AU', 'Oceania', 'Austrália e Nova Zelândia', '', '009', '053', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Áustria', 'AT', 'AUT', '040', 'ISO 3166-2:AT', 'Europa', 'Europa Ocidental', '', '150', '155', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Azerbaijão', 'AZ', 'AZE', '031', 'ISO 3166-2:AZ', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Bahamas', 'BS', 'BHS', '044', 'ISO 3166-2:BS', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Bahrein', 'BH', 'BHR', '048', 'ISO 3166-2:BH', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Bangladesh', 'BD', 'BGD', '050', 'ISO 3166-2:BD', 'Ásia', 'Sul da Ásia', '', '142', '034', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Barbados', 'BB', 'BRB', '052', 'ISO 3166-2:BB', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Bielorrússia', 'BY', 'BLR', '112', 'ISO 3166-2:BY', 'Europa', 'Europa Oriental', '', '150', '151', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Bélgica', 'BE', 'BEL', '056', 'ISO 3166-2:BE', 'Europa', 'Europa Ocidental', '', '150', '155', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Belize', 'BZ', 'BLZ', '084', 'ISO 3166-2:BZ', 'Américas', 'América Latina e Caribe', 'América Central', '019', '419', '013');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Benim', 'BJ', 'BEN', '204', 'ISO 3166-2: BJ', 'África', 'África Subsaariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Bermudas', 'BM', 'BMU', '060', 'ISO 3166-2:BM', 'Américas', 'América do Norte', '', '019', '021', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Bolívia', 'BO', 'BOL', '068', 'ISO 3166-2:BO', 'Américas', 'América Latina e Caribe', 'América do Sul', '019', '419', '005');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Bósnia e Herzegovina', 'BA', 'BIH', '070', 'ISO 3166-2:BA', 'Europa', 'Sul da Europa', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Botsuana', 'BW', 'BWA', '072', 'ISO 3166-2: BW', 'África', 'África Subsaariana', 'África Austral', '002', '202', '018');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Brasil', 'BR', 'BRA', '076', 'ISO 3166-2:BR', 'Américas', 'América Latina e Caribe', 'América do Sul', '019', '419', '005');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Território Britânico do Oceano Índico', 'IO', 'IOT', '086', 'ISO 3166-2: IO', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Brunei', 'BN', 'BRN', '096', 'ISO 3166-2:BN', 'Ásia', 'Sudeste Asiático', '', '142', '035', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Bulgária', 'BG', 'BGR', '100', 'ISO 3166-2:BG', 'Europa', 'Europa Oriental', '', '150', '151', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Burkina Faso', 'BF', 'BFA', '854', 'ISO 3166-2: BF', 'África', 'África Subsaariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Burundi', 'BI', 'BDI', '108', 'ISO 3166-2: BI', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Cabo Verde', 'CV', 'CPV', '132', 'ISO 3166-2:CV', 'África', 'África Subsariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Camboja', 'KH', 'KHM', '116', 'ISO 3166-2: KH', 'Ásia', 'Sudeste Asiático', '', '142', '035', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Camarões', 'CM', 'CMR', '120', 'ISO 3166-2: CM', 'África', 'África Subsaariana', 'África Média', '002', '202', '017');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Canadá', 'CA', 'CAN', '124', 'ISO 3166-2:CA', 'Américas', 'América do Norte', '', '019', '021', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Ilhas Cayman', 'KY', 'CYM', '136', 'ISO 3166-2: KY', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('República Centro-Africana', 'CF', 'CAF', '140', 'ISO 3166-2:CF', 'África', 'África Subsaariana', 'África Média', '002', '202', '017');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Chade', 'TD', 'TCD', '148', 'ISO 3166-2: TD', 'África', 'África Subsaariana', 'África Média', '002', '202', '017');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Chile', 'CL', 'CHL', '152', 'ISO 3166-2:CL', 'Américas', 'América Latina e Caribe', 'América do Sul', '019', '419', '005');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('China', 'CN', 'CHN', '156', 'ISO 3166-2: CN', 'Ásia', 'Ásia Oriental', '', '142', '030', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Colômbia', 'CO', 'COL', '170', 'ISO 3166-2:CO', 'Américas', 'América Latina e Caribe', 'América do Sul', '019', '419', '005');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Comores', 'KM', 'COM', '174', 'ISO 3166-2:KM', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Congo', 'CG', 'COG', '178', 'ISO 3166-2: CG', 'África', 'África Subsaariana', 'África Média', '002', '202', '017');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Ilhas Cook', 'CK', 'COK', '184', 'ISO 3166-2: CK', 'Oceania', 'Polinésia', '', '009', '061', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Costa Rica', 'CR', 'CRI', '188', 'ISO 3166-2:CR', 'Américas', 'América Latina e Caribe', 'América Central', '019', '419', '013');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Croácia', 'HR', 'HRV', '191', 'ISO 3166-2:HR', 'Europa', 'Sul da Europa', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Cuba', 'CU', 'CUB', '192', 'ISO 3166-2:', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Chipre', 'CY', 'CYP', '196', 'ISO 3166-2:CY', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Chéquia', 'CZ', 'CZE', '203', 'ISO 3166-2:CZ', 'Europa', 'Europa Oriental', '', '150', '151', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Dinamarca', 'DK', 'DNK', '208', 'ISO 3166-2:DK', 'Europa', 'Norte da Europa', '', '150', '154', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Djibouti', 'DJ', 'DJI', '262', 'ISO 3166-2:DJ', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Dominica', 'DM', 'DMA', '212', 'ISO 3166-2:DM', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('República Dominicana', 'DO', 'DOM', '214', 'ISO 3166-2:DO', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Equador', 'CE', 'ECU', '218', 'ISO 3166-2:CE', 'Américas', 'América Latina e Caraíbas', 'América do Sul', '019', '419', '005');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Egito', 'EG', 'EGY', '818', 'ISO 3166-2:EG', 'África', 'Norte da África', '', '002', '015', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('El Salvador', 'SV', 'SLV', '222', 'ISO 3166-2:SV', 'Américas', 'América Latina e Caribe', 'América Central', '019', '419', '013');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Guiné Equatorial', 'GQ', 'GNQ', '226', 'ISO 3166-2: GQ', 'África', 'África Subsaariana', 'África Média', '002', '202', '017');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Eritreia', 'ER', 'ERI', '232', 'ISO 3166-2:ER', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Estónia', 'EE', 'EST', '233', 'ISO 3166-2:EE', 'Europa', 'Norte da Europa', '', '150', '154', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Etiópia', 'ET', 'ETH', '231', 'ISO 3166-2: ET', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Finlândia', 'FI', 'FIN', '246', 'ISO 3166-2:FI', 'Europa', 'Norte da Europa', '', '150', '154', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('França', 'FR', 'FRA', '250', 'ISO 3166-2:FR', 'Europa', 'Europa Ocidental', '', '150', '155', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Gabão', 'GA', 'GAB', '266', 'ISO 3166-2:GA', 'África', 'África Subsaariana', 'África Média', '002', '202', '017');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Gâmbia', 'GM', 'GMB', '270', 'ISO 3166-2: GM', 'África', 'África Subsaariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Geórgia', 'GE', 'GEO', '268', 'ISO 3166-2: GE', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Alemanha', 'DE', 'DEU', '276', 'ISO 3166-2:DE', 'Europa', 'Europa Ocidental', '', '150', '155', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Gana', 'GH', 'GHA', '288', 'ISO 3166-2: GH', 'África', 'África Subsaariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Gibraltar', 'GI', 'GIB', '292', 'ISO 3166-2:GI', 'Europa', 'Sul da Europa', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Grécia', 'GR', 'GRC', '300', 'ISO 3166-2:GR', 'Europa', 'Sul da Europa', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Groenlândia', 'GL', 'GRL', '304', 'ISO 3166-2:GL', 'Américas', 'América do Norte', '', '019', '021', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Granada', 'GD', 'GRD', '308', 'ISO 3166-2:GD', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Guadalupe', 'GP', 'GLP', '312', 'ISO 3166-2:GP', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Guatemala', 'GT', 'GTM', '320', 'ISO 3166-2:GT', 'Américas', 'América Latina e Caribe', 'América Central', '019', '419', '013');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Guernsey', 'GG', 'GGY', '831', 'ISO 3166-2:GG', 'Europa', 'Norte da Europa', '', '150', '154', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Guiné', 'GN', 'GIN', '324', 'ISO 3166-2: GN', 'África', 'África Subsaariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Guiné-Bissau', 'GW', 'GNB', '624', 'ISO 3166-2:GW', 'África', 'África Subsariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Guiana', 'GY', 'GUY', '328', 'ISO 3166-2:GY', 'Américas', 'América Latina e Caribe', 'América do Sul', '019', '419', '005');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Haiti', 'HT', 'HTI', '332', 'ISO 3166-2:HT', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Santa Sé', 'VA', 'IVA', '336', 'ISO 3166-2:VA', 'Europa', 'Europa Meridional', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Honduras', 'HN', 'HND', '340', 'ISO 3166-2:HN', 'Américas', 'América Latina e Caribe', 'América Central', '019', '419', '013');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Hong Kong', 'HK', 'HKG', '344', 'ISO 3166-2: HK', 'Ásia', 'Ásia Oriental', '', '142', '030', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Hungria', 'HU', 'HUN', '348', 'ISO 3166-2:HU', 'Europa', 'Europa Oriental', '', '150', '151', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Islândia', 'IS', 'ISL', '352', 'ISO 3166-2:IS', 'Europa', 'Norte da Europa', '', '150', '154', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Índia', 'IN', 'IND', '356', 'ISO 3166-2:IN', 'Ásia', 'Sul da Ásia', '', '142', '034', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Indonésia', 'ID', 'IDN', '360', 'ISO 3166-2:ID', 'Ásia', 'Sudeste Asiático', '', '142', '035', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Irão', 'IR', 'IRN', '364', 'ISO 3166-2:IR', 'Ásia', 'Sul da Ásia', '', '142', '034', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Iraque', 'IQ', 'IRQ', '368', 'ISO 3166-2:IQ', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Irlanda', 'IE', 'IRL', '372', 'ISO 3166-2:IE', 'Europa', 'Norte da Europa', '', '150', '154', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Ilha de Man', 'IM', 'IMN', '833', 'ISO 3166-2:IM', 'Europa', 'Norte da Europa', '', '150', '154', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Israel', 'IL', 'ISR', '376', 'ISO 3166-2:IL', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Itália', 'IT', 'ITA', '380', 'ISO 3166-2:IT', 'Europa', 'Sul da Europa', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Jamaica', 'JM', 'JAM', '388', 'ISO 3166-2: JM', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Japão', 'JP', 'JPN', '392', 'ISO 3166-2:JP', 'Ásia', 'Ásia Oriental', '', '142', '030', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Jersey', 'JE', 'JEY', '832', 'ISO 3166-2:JE', 'Europa', 'Norte da Europa', '', '150', '154', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Jordânia', 'JO', 'JOR', '400', 'ISO 3166-2:JO', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Cazaquistão', 'KZ', 'KAZ', '398', 'ISO 3166-2:KZ', 'Ásia', 'Ásia Central', '', '142', '143', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Quênia', 'KE', 'KEN', '404', 'ISO 3166-2: KE', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Kiribati', 'KI', 'KIR', '296', 'ISO 3166-2:KI', 'Oceania', 'Micronésia', '', '009', '057', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Coreia', 'KP', 'PRK', '408', 'ISO 3166-2:KP', 'Ásia', 'Ásia Oriental', '', '142', '030', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Coreia', 'KR', 'KOR', '410', 'ISO 3166-2:KR', 'Ásia', 'Ásia Oriental', '', '142', '030', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Kuwait', 'KW', 'KWT', '414', 'ISO 3166-2: KW', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Quirguistão', 'KG', 'KGZ', '417', 'ISO 3166-2: KG', 'Ásia', 'Ásia Central', '', '142', '143', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Laos', 'LA', 'LAO', '418', 'ISO 3166-2:LA', 'Ásia', 'Sudeste Asiático', '', '142', '035', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Letónia', 'LV', 'LVA', '428', 'ISO 3166-2:LV', 'Europa', 'Norte da Europa', '', '150', '154', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Líbano', 'LB', 'LBN', '422', 'ISO 3166-2:LB', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Lesoto', 'LS', 'LSO', '426', 'ISO 3166-2:LS', 'África', 'África Subsaariana', 'África Austral', '002', '202', '018');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Libéria', 'LR', 'LBR', '430', 'ISO 3166-2: LR', 'África', 'África Subsaariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Líbia', 'LY', 'LBY', '434', 'ISO 3166-2:LY', 'África', 'Norte da África', '', '002', '015', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Liechtenstein', 'LI', 'LIE', '438', 'ISO 3166-2:LI', 'Europa', 'Europa Ocidental', '', '150', '155', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Lituânia', 'LT', 'LTU', '440', 'ISO 3166-2:LT', 'Europa', 'Norte da Europa', '', '150', '154', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Luxemburgo', 'LU', 'LUX', '442', 'ISO 3166-2:LU', 'Europa', 'Europa Ocidental', '', '150', '155', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Macau', 'MO', 'MAC', '446', 'ISO 3166-2:MO', 'Ásia', 'Ásia Oriental', '', '142', '030', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Madagáscar', 'MG', 'MDG', '450', 'ISO 3166-2: MG', 'África', 'África Subsariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Malawi', 'MW', 'MWI', '454', 'ISO 3166-2: MW', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Malásia', 'MY', 'MYS', '458', 'ISO 3166-2:MY', 'Ásia', 'Sudeste Asiático', '', '142', '035', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Maldivas', 'MV', 'MDV', '462', 'ISO 3166-2:MV', 'Ásia', 'Sul da Ásia', '', '142', '034', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Mali', 'ML', 'MLI', '466', 'ISO 3166-2: ML', 'África', 'África Subsaariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Malta', 'MT', 'MLT', '470', 'ISO 3166-2: MT', 'Europa', 'Europa do Sul', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Martinica', 'MQ', 'MTQ', '474', 'ISO 3166-2:MQ', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Mauritânia', 'MR', 'MRT', '478', 'ISO 3166-2:MR', 'África', 'África Subsaariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Maurícia', 'MU', 'MUS', '480', 'ISO 3166-2:MU', 'África', 'África Subsariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Mayotte', 'YT', 'MYT', '175', 'ISO 3166-2: YT', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('México', 'MX', 'MEX', '484', 'ISO 3166-2:MX', 'Américas', 'América Latina e Caribe', 'América Central', '019', '419', '013');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Moldávia', 'MD', 'MDA', '498', 'ISO 3166-2:MD', 'Europa', 'Europa Oriental', '', '150', '151', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Mónaco', 'MC', 'MCO', '492', 'ISO 3166-2:MC', 'Europa', 'Europa Ocidental', '', '150', '155', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Mongólia', 'MN', 'MNG', '496', 'ISO 3166-2:MN', 'Ásia', 'Ásia Oriental', '', '142', '030', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Montenegro', 'ME', 'MNE', '499', 'ISO 3166-2:ME', 'Europa', 'Sul da Europa', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Montserrat', 'MS', 'MSR', '500', 'ISO 3166-2:MS', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Marrocos', 'MA', 'MAR', '504', 'ISO 3166-2:MA', 'África', 'Norte de África', '', '002', '015', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Moçambique', 'MZ', 'MOÇAMBIQUE', '508', 'ISO 3166-2:MZ', 'África', 'África Subsariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Mianmar', 'MM', 'MMR', '104', 'ISO 3166-2: MM', 'Ásia', 'Sudeste Asiático', '', '142', '035', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Namíbia', 'NA', 'NAM', '516', 'ISO 3166-2: NA', 'África', 'África Subsaariana', 'África Austral', '002', '202', '018');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Nauru', 'NR', 'NRU', '520', 'ISO 3166-2:NR', 'Oceania', 'Micronésia', '', '009', '057', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Nepal', 'NP', 'NPL', '524', 'ISO 3166-2:NP', 'Ásia', 'Sul da Ásia', '', '142', '034', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Países Baixos', 'NL', 'NLD', '528', 'ISO 3166-2:NL', 'Europa', 'Europa Ocidental', '', '150', '155', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Nova Zelândia', 'NZ', 'NZL', '554', 'ISO 3166-2: NZ', 'Oceania', 'Austrália e Nova Zelândia', '', '009', '053', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Nicarágua', 'NI', 'NIC', '558', 'ISO 3166-2:NI', 'Américas', 'América Latina e Caribe', 'América Central', '019', '419', '013');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Níger', 'NE', 'NER', '562', 'ISO 3166-2: NE', 'África', 'África Subsaariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Nigéria', 'NG', 'NGA', '566', 'ISO 3166-2: NG', 'África', 'África Subsaariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Macedónia do Norte', 'MK', 'MKD', '807', 'ISO 3166-2:MK', 'Europa', 'Sul da Europa', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Noruega', 'NO', 'NOR', '578', 'ISO 3166-2:NO', 'Europa', 'Norte da Europa', '', '150', '154', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Omã', 'OM', 'OMN', '512', 'ISO 3166-2:OM', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Paquistão', 'PK', 'PAK', '586', 'ISO 3166-2:PK', 'Ásia', 'Sul da Ásia', '', '142', '034', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Palau', 'PW', 'PLW', '585', 'ISO 3166-2:PW', 'Oceania', 'Micronésia', '', '009', '057', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Palestina', 'PS', 'PSE', '275', 'ISO 3166-2:PS', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Panamá', 'PA', 'PAN', '591', 'ISO 3166-2:PA', 'Américas', 'América Latina e Caribe', 'América Central', '019', '419', '013');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Paraguai', 'PY', 'PRY', '600', 'ISO 3166-2:PY', 'Américas', 'América Latina e Caribe', 'América do Sul', '019', '419', '005');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Peru', 'PE', 'PER', '604', 'ISO 3166-2:PE', 'Américas', 'América Latina e Caribe', 'América do Sul', '019', '419', '005');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Filipinas', 'PH', 'PHL', '608', 'ISO 3166-2:PH', 'Ásia', 'Sudeste Asiático', '', '142', '035', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Polónia', 'PL', 'POL', '616', 'ISO 3166-2: PL', 'Europa', 'Europa Oriental', '', '150', '151', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Portugal', 'PT', 'PRT', '620', 'ISO 3166-2:PT', 'Europa', 'Sul da Europa', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Porto Rico', 'PR', 'PRI', '630', 'ISO 3166-2:PR', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Qatar', 'QA', 'QAT', '634', 'ISO 3166-2:QA', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Reunião', 'RE', 'REU', '638', 'ISO 3166-2:RE', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Roménia', 'RO', 'ROU', '642', 'ISO 3166-2:RO', 'Europa', 'Europa Oriental', '', '150', '151', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Federação Russa', 'RU', 'RUS', '643', 'ISO 3166-2:RU', 'Europa', 'Europa Oriental', '', '150', '151', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Ruanda', 'RW', 'RWA', '646', 'ISO 3166-2: RW', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Samoa', 'WS', 'WSM', '882', 'ISO 3166-2:WS', 'Oceania', 'Polinésia', '', '009', '061', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('San Marino', 'SM', 'SMR', '674', 'ISO 3166-2:SM', 'Europa', 'Sul da Europa', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('São Tomé e Príncipe', 'ST', 'STP', '678', 'ISO 3166-2:ST', 'África', 'África Subsariana', 'África Média', '002', '202', '017');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Arábia Saudita', 'SA', 'SAU', '682', 'ISO 3166-2:SA', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Senegal', 'SN', 'SEN', '686', 'ISO 3166-2:SN', 'África', 'África Subsaariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Sérvia', 'RS', 'SRB', '688', 'ISO 3166-2:RS', 'Europa', 'Sul da Europa', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Serra Leoa', 'SL', 'SLE', '694', 'ISO 3166-2:SL', 'África', 'África Subsaariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Singapura', 'SG', 'SGP', '702', 'ISO 3166-2:SG', 'Ásia', 'Sudeste Asiático', '', '142', '035', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Eslováquia', 'SK', 'SVK', '703', 'ISO 3166-2:SK', 'Europa', 'Europa Oriental', '', '150', '151', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Eslovénia', 'SI', 'SVN', '705', 'ISO 3166-2:SI', 'Europa', 'Sul da Europa', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Somália', 'SO', 'SOM', '706', 'ISO 3166-2: SO', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('África do Sul', 'ZA', 'ZAF', '710', 'ISO 3166-2: ZA', 'África', 'África Subsaariana', 'África Austral', '002', '202', '018');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Geórgia do Sul e Ilhas Sandwich do Sul', 'GS', 'SGS', '239', 'ISO 3166-2: GS', 'Américas', 'América Latina e Caribe', 'América do Sul', '019.419.005', null, null);''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Sudão do Sul', 'SS', 'SSD', '728', 'ISO 3166-2: SS', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Espanha', 'ES', 'ESP', '724', 'ISO 3166-2:ES', 'Europa', 'Sul da Europa', '', '150', '039', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Sri Lanka', 'LK', 'LKA', '144', 'ISO 3166-2:LK', 'Ásia', 'Sul da Ásia', '', '142', '034', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Sudão', 'SD', 'SDN', '729', 'ISO 3166-2:SD', 'África', 'Norte da África', '', '002', '015', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Suriname', 'SR', 'SUR', '740', 'ISO 3166-2:SR', 'Américas', 'América Latina e Caribe', 'América do Sul', '019', '419', '005');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Svalbard e jan Mayen', 'SJ', 'SJM', '744', 'ISO 3166-2:SJ', 'Europa', 'Norte da Europa', '', '150', '154', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Suécia', 'SE', 'SWE', '752', 'ISO 3166-2:SE', 'Europa', 'Norte da Europa', '', '150', '154', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Suíça', 'CH', 'CHE', '756', 'ISO 3166-2:CH', 'Europa', 'Europa Ocidental', '', '150', '155', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('República Árabe Síria', 'SY', 'SYR', '760', 'ISO 3166-2:SY', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Taiwan', 'TW', 'TWN', '158', 'ISO 3166-2: TW', '', '', '', '', '', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Tajiquistão', 'TJ', 'TJK', '762', 'ISO 3166-2:TJ', 'Ásia', 'Ásia Central', '', '142', '143', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Tanzânia', 'TZ', 'TZA', '834', 'ISO 3166-2:TZ', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Tailândia', 'TH', 'THA', '764', 'ISO 3166-2:TH', 'Ásia', 'Sudeste Asiático', '', '142', '035', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Timor-Leste', 'TL', 'TLS', '626', 'ISO 3166-2:TL', 'Ásia', 'Sudeste Asiático', '', '142', '035', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Togo', 'TG', 'TGO', '768', 'ISO 3166-2:TG', 'África', 'África Subsaariana', 'África Ocidental', '002', '202', '011');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Trinidad e Tobago', 'TT', 'TTO', '780', 'ISO 3166-2:TT', 'Américas', 'América Latina e Caribe', 'Caribe', '019', '419', '029');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Tunísia', 'TN', 'TUN', '788', 'ISO 3166-2:TN', 'África', 'Norte da África', '', '002', '015', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Turquia', 'TR', 'TUR', '792', 'ISO 3166-2:TR', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Turquemenistão', 'TM', 'TKM', '795', 'ISO 3166-2:TM', 'Ásia', 'Ásia Central', '', '142', '143', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Uganda', 'UG', 'UGA', '800', 'ISO 3166-2: UG', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Ucrânia', 'UA', 'UKR', '804', 'ISO 3166-2: UA', 'Europa', 'Europa Oriental', '', '150', '151', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Emirados Árabes Unidos', 'AE', 'ARE', '784', 'ISO 3166-2:AE', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Reino Unido da Grã-Bretanha e Irlanda do Norte', 'GB', 'GBR', '826', 'ISO 3166-2:GB', 'Europa', 'Norte da Europa', '', '150', '154', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Estados Unidos da América', 'EUA', 'EUA', '840', 'ISO 3166-2:EUA', 'Américas', 'América do Norte', '', '019', '021', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Uruguai', 'UY', 'URY', '858', 'ISO 3166-2:UY', 'Américas', 'América Latina e Caribe', 'América do Sul', '019', '419', '005');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Uzbequistão', 'UZ', 'UZB', '860', 'ISO 3166-2:UZ', 'Ásia', 'Ásia Central', '', '142', '143', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Venezuela', 'VE', 'VEN', '862', 'ISO 3166-2:VE', 'Américas', 'América Latina e Caribe', 'América do Sul', '019', '419', '005');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Vietname', 'VN', 'VNM', '704', 'ISO 3166-2:VN', 'Ásia', 'Sudeste Asiático', '', '142', '035', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Wallis e Futuna', 'WF', 'WLF', '876', 'ISO 3166-2:WF', 'Oceania', 'Polinésia', '', '009', '061', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Saara Ocidental', 'EH', 'ESH', '732', 'ISO 3166-2:EH', 'África', 'Norte da África', '', '002', '015', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Iêmen', 'YE', 'YEM', '887', 'ISO 3166-2:YE', 'Ásia', 'Ásia Ocidental', '', '142', '145', '');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Zâmbia', 'ZM', 'ZMB', '894', 'ISO 3166-2: ZM', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO countrys (name, alpha_2, alpha_3, country_code, iso_3166_2, region, sub_region, intermediate_region, region_code, sub_region_code, intermediate_region_code) VALUES ('Zimbábue', 'ZW', 'ZWE', '716', 'ISO 3166-2: ZW', 'África', 'África Subsaariana', 'África Oriental', '002', '202', '014');''')
    cursor.execute('''INSERT INTO payments_mt (payment_name, payment_description) values('CC','Cartão crédito');''')
    cursor.execute('''INSERT INTO payments_mt (payment_name, payment_description) values('CD','Cartão débito');''')
    cursor.execute('''INSERT INTO payments_mt (payment_name, payment_description) values('CH','Cheque bancário');''')
    cursor.execute('''INSERT INTO payments_mt (payment_name, payment_description) values('CI','Crédito documentário internacional');''')
    cursor.execute('''INSERT INTO payments_mt (payment_name, payment_description) values('CO','Cheque ou cartão oferta');''')
    cursor.execute('''INSERT INTO payments_mt (payment_name, payment_description) values('CS','Compensação de saldos em conta corrente');''')
    cursor.execute('''INSERT INTO payments_mt (payment_name, payment_description) values('DE','Dinheiro eletrónico,fidelidade,pontos');''')
    cursor.execute('''INSERT INTO payments_mt (payment_name, payment_description) values('LC','Letra comercial');''')
    cursor.execute('''INSERT INTO payments_mt (payment_name, payment_description) values('MB','Multibanco');''')
    cursor.execute('''INSERT INTO payments_mt (payment_name, payment_description) values('NU','Numerário');''')
    cursor.execute('''INSERT INTO payments_mt (payment_name, payment_description) values('OU','Outros meios');''')
    cursor.execute('''INSERT INTO payments_mt (payment_name, payment_description) values('PR','Permuta de bens');''')
    cursor.execute('''INSERT INTO payments_mt (payment_name, payment_description) values('TB','Transferência bancária ou débito direto');''')
    cursor.execute('''INSERT INTO payments_mt (payment_name, payment_description) values('TR','títulos refeição, educação, etc.');''')

    cursor.execute('''INSERT INTO product_types (ptype_id, ptype_name) VALUES ('P', 'Produtos');''')
    cursor.execute('''INSERT INTO product_types (ptype_id, ptype_name) VALUES ('S', 'Serviços');''')
    cursor.execute('''INSERT INTO product_types (ptype_id, ptype_name) VALUES ('O', 'Outros (Ex: portes debitados, adiantamentos recebidos ou alienação de ativos)');''')
    cursor.execute('''INSERT INTO product_types (ptype_id, ptype_name) VALUES ('E', 'Impostos Especiais de Consumo – (ex.:IABA, ISP, IT)');''')
    cursor.execute('''INSERT INTO product_types (ptype_id, ptype_name)VALUES ('I',  'Impostos, taxas e encargos parafiscais – exceto IVA e IS que deverão ser refletidos na tabela 2.5 – Tabela de impostos (TaxTable) e Impostos Especiais de Consumo, que deverão ser preenchidos com o código “E”.');''')

    cursor.execute('''INSERT INTO transaction_types (tr_type_id, tr_type_name)VALUES ('N',  'Normal');''')
    cursor.execute('''INSERT INTO transaction_types (tr_type_id, tr_type_name)VALUES ('R',  'Regularização do perido de tributação');''')
    cursor.execute('''INSERT INTO transaction_types (tr_type_id, tr_type_name)VALUES ('A',  'Apuramento de resultados');''')
    cursor.execute('''INSERT INTO transaction_types (tr_type_id, tr_type_name)VALUES ('J',  'Movimentos de ajustamento');''')

    cursor.execute('''INSERT INTO grouping_category (gr_cat_id, gr_cat_name) VALUES ('GR', 'Conta de 1.o grau da contabilidade geral');''')
    cursor.execute('''INSERT INTO grouping_category (gr_cat_id, gr_cat_name) VALUES ('GA', 'Conta agregadora ou integradora da contabilidade geral');''')
    cursor.execute('''INSERT INTO grouping_category (gr_cat_id, gr_cat_name) VALUES ('GM', 'Conta de movimento da contabilidade geral');''')
    cursor.execute('''INSERT INTO grouping_category (gr_cat_id, gr_cat_name) VALUES ('AR', 'Conta de 1.o grau da contabilidade analítica');''')
    cursor.execute('''INSERT INTO grouping_category (gr_cat_id, gr_cat_name) VALUES ('AA', 'Conta agregadora ou integradora da contabilidade analítica');''')
    cursor.execute('''INSERT INTO grouping_category (gr_cat_id, gr_cat_name) VALUES ('AM', 'Conta de movimento da contabilidade analítica');''')

    cursor.execute('''INSERT INTO invoice_status (in_stat_id, in_stat_name)VALUES ('N',  'Normal');''')
    cursor.execute('''INSERT INTO invoice_status (in_stat_id, in_stat_name)VALUES ('S',  'Autofaturação');''')
    cursor.execute('''INSERT INTO invoice_status (in_stat_id, in_stat_name)VALUES ('A',  'Documento anulado');''')
    cursor.execute('''INSERT INTO invoice_status (in_stat_id, in_stat_name)VALUES ('R',  'Documento de resumo');''')
    cursor.execute('''INSERT INTO invoice_status (in_stat_id, in_stat_name)VALUES ('F',  'Documento faturado');''')

    cursor.execute('''INSERT INTO source_billing (billing_id, billing_name)VALUES ('P',  'Documento produzido na aplicação');''')
    cursor.execute('''INSERT INTO source_billing (billing_id, billing_name)VALUES ('I',  'Documento integrado e produzido noutra aplicação');''')
    cursor.execute('''INSERT INTO source_billing (billing_id, billing_name)VALUES ('M',  'Documento proveniente de recuperação ou de emissão manual');''')

    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('FT','Fatura');''')
    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('FS','Fatura simplificada');''')
    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('FR','Fatura-recib');''')
    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('ND','Nota de débito');''')
    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('NC','Nota de crédito');''')
    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('VD','Venda a dinheiro');''')
    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('TV','Talão de venda; (a)');''')
    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('TD','Talão de devolução');''')
    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('AA','Alienação de ativos');''')
    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('DA','Devolução de ativos');''')
    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('RP','Prémio ou recibo de prémio');''')
    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('RE','Estorno ou recibo de estorno');''')
    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('CS','Imputação a co-seguradoras');''')
    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('LD','Imputação a co-seguradora líder');''')
    cursor.execute('''INSERT INTO invoice_type (in_type_id, in_type_name) VALUES ('RA','Resseguro aceite');''')
    conn.commit()
    conn.close()

if __name__ == '__main__':
    pass

