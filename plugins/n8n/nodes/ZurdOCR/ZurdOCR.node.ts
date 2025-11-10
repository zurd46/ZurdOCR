import {
	IExecuteFunctions,
	INodeExecutionData,
	INodeType,
	INodeTypeDescription,
	NodeOperationError,
	IDataObject,
} from 'n8n-workflow';

import FormData from 'form-data';
import { Readable } from 'stream';

export class ZurdOCR implements INodeType {
	description: INodeTypeDescription = {
		displayName: 'ZurdOCR',
		name: 'zurdOCR',
		icon: 'file:zurdocr.svg',
		group: ['transform'],
		version: 1,
		subtitle: '={{$parameter["operation"] + ": " + $parameter["resource"]}}',
		description: 'Interact with ZurdOCR API for OCR, text parsing, and structured data extraction',
		defaults: {
			name: 'ZurdOCR',
		},
		inputs: ['main'],
		outputs: ['main'],
		credentials: [
			{
				name: 'zurdOCRApi',
				required: true,
			},
		],
		properties: [
			{
				displayName: 'Resource',
				name: 'resource',
				type: 'options',
				noDataExpression: true,
				options: [
					{
						name: 'OCR',
						value: 'ocr',
					},
					{
						name: 'Text Parsing',
						value: 'textParsing',
					},
					{
						name: 'Structured Data',
						value: 'structuredData',
					},
				],
				default: 'ocr',
			},

			// OCR Operations
			{
				displayName: 'Operation',
				name: 'operation',
				type: 'options',
				noDataExpression: true,
				displayOptions: {
					show: {
						resource: ['ocr'],
					},
				},
				options: [
					{
						name: 'Process Image',
						value: 'processImage',
						description: 'Extract text from an image using OCR',
						action: 'Process image with OCR',
					},
				],
				default: 'processImage',
			},

			// Text Parsing Operations
			{
				displayName: 'Operation',
				name: 'operation',
				type: 'options',
				noDataExpression: true,
				displayOptions: {
					show: {
						resource: ['textParsing'],
					},
				},
				options: [
					{
						name: 'Parse Text',
						value: 'parseText',
						description: 'Parse OCR text into structured sections',
						action: 'Parse text into sections',
					},
				],
				default: 'parseText',
			},

			// Structured Data Operations
			{
				displayName: 'Operation',
				name: 'operation',
				type: 'options',
				noDataExpression: true,
				displayOptions: {
					show: {
						resource: ['structuredData'],
					},
				},
				options: [
					{
						name: 'Extract',
						value: 'extract',
						description: 'Extract structured data from parsed sections',
						action: 'Extract structured data',
					},
				],
				default: 'extract',
			},

			// OCR Fields
			{
				displayName: 'Input Type',
				name: 'inputType',
				type: 'options',
				displayOptions: {
					show: {
						resource: ['ocr'],
						operation: ['processImage'],
					},
				},
				options: [
					{
						name: 'Binary Data',
						value: 'binary',
					},
					{
						name: 'URL',
						value: 'url',
					},
				],
				default: 'binary',
				description: 'Whether to use binary data from previous node or a URL',
			},
			{
				displayName: 'Binary Property',
				name: 'binaryProperty',
				type: 'string',
				default: 'data',
				required: true,
				displayOptions: {
					show: {
						resource: ['ocr'],
						operation: ['processImage'],
						inputType: ['binary'],
					},
				},
				description: 'Name of the binary property which contains the image',
			},
			{
				displayName: 'Image URL',
				name: 'imageUrl',
				type: 'string',
				default: '',
				required: true,
				displayOptions: {
					show: {
						resource: ['ocr'],
						operation: ['processImage'],
						inputType: ['url'],
					},
				},
				description: 'URL of the image to process',
			},
			{
				displayName: 'Language',
				name: 'language',
				type: 'options',
				displayOptions: {
					show: {
						resource: ['ocr'],
						operation: ['processImage'],
					},
				},
				options: [
					{
						name: 'Auto Detect',
						value: 'auto',
					},
					{
						name: 'German',
						value: 'de',
					},
					{
						name: 'English',
						value: 'en',
					},
					{
						name: 'French',
						value: 'fr',
					},
					{
						name: 'Spanish',
						value: 'es',
					},
					{
						name: 'Italian',
						value: 'it',
					},
				],
				default: 'auto',
				description: 'Language of the text in the image',
			},
			{
				displayName: 'Additional Options',
				name: 'additionalOptions',
				type: 'collection',
				placeholder: 'Add Option',
				default: {},
				displayOptions: {
					show: {
						resource: ['ocr'],
						operation: ['processImage'],
					},
				},
				options: [
					{
						displayName: 'Use GPU',
						name: 'useGpu',
						type: 'boolean',
						default: false,
						description: 'Whether to use GPU for faster processing',
					},
					{
						displayName: 'Confidence Threshold',
						name: 'confidenceThreshold',
						type: 'number',
						typeOptions: {
							minValue: 0,
							maxValue: 1,
							numberPrecision: 2,
						},
						default: 0.5,
						description: 'Minimum confidence score for text detection',
					},
				],
			},

			// Text Parsing Fields
			{
				displayName: 'OCR Result',
				name: 'ocrResult',
				type: 'json',
				default: '',
				required: true,
				displayOptions: {
					show: {
						resource: ['textParsing'],
						operation: ['parseText'],
					},
				},
				description: 'OCR result to parse (can be from previous node)',
			},
			{
				displayName: 'Additional Options',
				name: 'additionalOptions',
				type: 'collection',
				placeholder: 'Add Option',
				default: {},
				displayOptions: {
					show: {
						resource: ['textParsing'],
						operation: ['parseText'],
					},
				},
				options: [
					{
						displayName: 'Min Confidence',
						name: 'minConfidence',
						type: 'number',
						typeOptions: {
							minValue: 0,
							maxValue: 1,
							numberPrecision: 2,
						},
						default: 0.5,
						description: 'Minimum confidence for section detection',
					},
				],
			},

			// Structured Data Fields
			{
				displayName: 'Parsed Sections',
				name: 'parsedSections',
				type: 'json',
				default: '',
				required: true,
				displayOptions: {
					show: {
						resource: ['structuredData'],
						operation: ['extract'],
					},
				},
				description: 'Parsed sections from text parsing (can be from previous node)',
			},
			{
				displayName: 'Schema Type',
				name: 'schemaType',
				type: 'options',
				displayOptions: {
					show: {
						resource: ['structuredData'],
						operation: ['extract'],
					},
				},
				options: [
					{
						name: 'Auto Detect',
						value: 'auto',
					},
					{
						name: 'Invoice',
						value: 'invoice',
					},
					{
						name: 'Receipt',
						value: 'receipt',
					},
					{
						name: 'Contract',
						value: 'contract',
					},
					{
						name: 'Custom',
						value: 'custom',
					},
				],
				default: 'auto',
				description: 'Type of document schema to use for extraction',
			},
			{
				displayName: 'Custom Schema',
				name: 'customSchema',
				type: 'json',
				default: '{}',
				displayOptions: {
					show: {
						resource: ['structuredData'],
						operation: ['extract'],
						schemaType: ['custom'],
					},
				},
				description: 'Custom JSON schema for data extraction',
			},
		],
	};

	async execute(this: IExecuteFunctions): Promise<INodeExecutionData[][]> {
		const items = this.getInputData();
		const returnData: INodeExecutionData[] = [];
		const credentials = await this.getCredentials('zurdOCRApi');

		const baseUrl = credentials.baseUrl as string || 'http://localhost:8000';
		const apiKey = credentials.apiKey as string;

		for (let i = 0; i < items.length; i++) {
			try {
				const resource = this.getNodeParameter('resource', i) as string;
				const operation = this.getNodeParameter('operation', i) as string;

				let responseData: any;

				if (resource === 'ocr') {
					if (operation === 'processImage') {
						const inputType = this.getNodeParameter('inputType', i) as string;
						const language = this.getNodeParameter('language', i) as string;
						const additionalOptions = this.getNodeParameter('additionalOptions', i, {}) as IDataObject;

						const formData = new FormData();

						if (inputType === 'binary') {
							const binaryPropertyName = this.getNodeParameter('binaryProperty', i) as string;
							const binaryData = this.helpers.assertBinaryData(i, binaryPropertyName);

							let uploadData: Buffer | Readable;
							if (binaryData.id) {
								uploadData = await this.helpers.getBinaryDataBuffer(i, binaryPropertyName);
							} else {
								uploadData = Buffer.from(binaryData.data, 'base64');
							}

							formData.append('file', uploadData, {
								filename: binaryData.fileName || 'image.png',
								contentType: binaryData.mimeType || 'image/png',
							});
						} else {
							const imageUrl = this.getNodeParameter('imageUrl', i) as string;
							formData.append('image_url', imageUrl);
						}

						if (language !== 'auto') {
							formData.append('language', language);
						}

						if (additionalOptions.useGpu !== undefined) {
							formData.append('use_gpu', String(additionalOptions.useGpu));
						}

						if (additionalOptions.confidenceThreshold !== undefined) {
							formData.append('confidence_threshold', String(additionalOptions.confidenceThreshold));
						}

						const response = await this.helpers.httpRequest({
							method: 'POST',
							url: `${baseUrl}/ocr/process`,
							body: formData,
							headers: {
								'X-API-Key': apiKey,
								...formData.getHeaders(),
							},
							json: false,
						});

						responseData = typeof response === 'string' ? JSON.parse(response) : response;
					}
				} else if (resource === 'textParsing') {
					if (operation === 'parseText') {
						const ocrResult = this.getNodeParameter('ocrResult', i) as string | IDataObject;
						const additionalOptions = this.getNodeParameter('additionalOptions', i, {}) as IDataObject;

						const body: IDataObject = {
							ocr_result: typeof ocrResult === 'string' ? JSON.parse(ocrResult) : ocrResult,
						};

						if (additionalOptions.minConfidence !== undefined) {
							body.min_confidence = additionalOptions.minConfidence;
						}

						responseData = await this.helpers.httpRequest({
							method: 'POST',
							url: `${baseUrl}/text/parse`,
							body,
							headers: {
								'X-API-Key': apiKey,
								'Content-Type': 'application/json',
							},
						});
					}
				} else if (resource === 'structuredData') {
					if (operation === 'extract') {
						const parsedSections = this.getNodeParameter('parsedSections', i) as string | IDataObject;
						const schemaType = this.getNodeParameter('schemaType', i) as string;

						const body: IDataObject = {
							sections: typeof parsedSections === 'string' ? JSON.parse(parsedSections) : parsedSections,
						};

						if (schemaType !== 'auto') {
							if (schemaType === 'custom') {
								const customSchema = this.getNodeParameter('customSchema', i) as string;
								body.schema = typeof customSchema === 'string' ? JSON.parse(customSchema) : customSchema;
							} else {
								body.document_type = schemaType;
							}
						}

						responseData = await this.helpers.httpRequest({
							method: 'POST',
							url: `${baseUrl}/data/extract`,
							body,
							headers: {
								'X-API-Key': apiKey,
								'Content-Type': 'application/json',
							},
						});
					}
				}

				returnData.push({
					json: responseData,
					pairedItem: { item: i },
				});

			} catch (error) {
				if (this.continueOnFail()) {
					returnData.push({
						json: {
							error: error.message,
						},
						pairedItem: { item: i },
					});
					continue;
				}
				throw new NodeOperationError(this.getNode(), error, { itemIndex: i });
			}
		}

		return [returnData];
	}
}
