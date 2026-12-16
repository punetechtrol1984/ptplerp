USE [PTPLDB]
GO

/****** Object:  Table [dbo].[POChecklist]    Script Date: 11/12/2026 4:59:59 PM ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

CREATE TABLE [dbo].[POChecklist](
	[id] [int] IDENTITY(1,1) NOT NULL,
	[customer] [nvarchar](255) NULL,
	[po_no] [nvarchar](100) NULL,
	[po_date] [date] NULL,
	[sales_unit] [nvarchar](100) NULL,
	[our_ref_no] [nvarchar](100) NULL,
	[distributed_involvement] [nvarchar](50) NULL,
	[industry_type] [nvarchar](150) NULL,
	[checklist_date] [date] NULL,
	[product_name] [nvarchar](max) NULL,
	[total_qty] [decimal](18, 2) NULL,
	[total_po_value] [decimal](18, 2) NULL,
	[discount] [decimal](18, 2) NULL,
	[discounted_price] [decimal](18, 2) NULL,
	[effective_discount] [decimal](10, 2) NULL,
	[remark] [nvarchar](max) NULL,
	[payment_terms] [nvarchar](max) NULL,
	[ld_applicable] [nvarchar](20) NULL,
	[ld_details] [nvarchar](max) NULL,
	[bank_guarantee] [nvarchar](50) NULL,
	[c1_cpg] [nvarchar](20) NULL,
	[format_enclosed] [nvarchar](20) NULL,
	[advance_received] [nvarchar](20) NULL,
	[price_basis] [nvarchar](50) NULL,
	[freight] [nvarchar](50) NULL,
	[freight_mode] [nvarchar](50) NULL,
	[packing_charges] [nvarchar](50) NULL,
	[packing_Type] [nvarchar](100) NULL,
	[transit_insurance] [nvarchar](50) NULL,
	[pre_despatch_intimation] [nvarchar](20) NULL,
	[transportation] [nvarchar](50) NULL,
	[name_of_transporter] [nvarchar](255) NULL,
	[delivery_period] [nvarchar](255) NULL,
	[warranty] [nvarchar](255) NULL,
	[tax_igst] [nvarchar](100) NULL,
	[tax_sgst] [nvarchar](100) NULL,
	[tax_cgst] [nvarchar](100) NULL,
	[tax_sez] [nvarchar](100) NULL,
	[tax_me] [nvarchar](100) NULL,
	[po_tax_confirms] [nvarchar](20) NULL,
	[gst_no_bill_to] [nvarchar](100) NULL,
	[gst_no_ship_to] [nvarchar](100) NULL,
	[bill_to_party] [nvarchar](max) NULL,
	[ship_to_party] [nvarchar](max) NULL,
	[oa_points] [nvarchar](max) NULL,
	[special_instruction] [nvarchar](max) NULL,
	[inspection] [nvarchar](20) NULL,
	[inspection_charges] [nvarchar](50) NULL,
	[tpi_charges] [nvarchar](50) NULL,
	[inspection_agency_details] [nvarchar](max) NULL,
	[doc_spada] [nvarchar](255) NULL,
	[docs_before_manufacturing] [nvarchar](500) NULL,
	[docs_prior_to_despatch] [nvarchar](500) NULL,
	[doc_manuals_copies] [nvarchar](50) NULL,
	[docs_from_factory] [nvarchar](500) NULL,
	[prepared_by] [nvarchar](150) NULL,
	[created_at] [datetime2](7) NOT NULL,
	[updated_at] [datetime2](7) NOT NULL,
	[reference_date] [date] NULL,
PRIMARY KEY CLUSTERED 
(
	[id] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY] TEXTIMAGE_ON [PRIMARY]
GO

ALTER TABLE [dbo].[POChecklist] ADD  DEFAULT (getdate()) FOR [created_at]
GO

ALTER TABLE [dbo].[POChecklist] ADD  DEFAULT (getdate()) FOR [updated_at]
GO

